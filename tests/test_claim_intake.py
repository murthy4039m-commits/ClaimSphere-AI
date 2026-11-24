
from datetime import date

import pytest

from claimsphere_ai.agents import claim_intake_agent
from claimsphere_ai.schemas.claim_schema import ClaimIntake


class FakeChain:
    def __init__(self, result):
        self.result = result

    def invoke(self, inputs):
        return self.result


class FakePrompt:
    def __or__(self, llm):
        return FakeChain(self.result)

    def __init__(self, result):
        self.result = result


def test_valid_claim_extraction(monkeypatch):

    expected = ClaimIntake(
        accident_date=date(2026, 11, 20),
        claim_type="Auto Insurance",
        vehicle_damage=["front bumper", "headlight"],
        accident_description="Car accident causing front damage.",
        missing_information=["Policy number"],
    )

    monkeypatch.setattr(
        claim_intake_agent,
        "get_structured_llm",
        lambda schema: object(),
    )

    monkeypatch.setattr(
        claim_intake_agent,
        "claim_intake_prompt",
        FakePrompt(expected),
    )

    result = claim_intake_agent.extract_claim(
        "My car was damaged on November 20, 2026."
    )

    assert result.accident_date == date(2026, 11, 20)
    assert "front bumper" in result.vehicle_damage


def test_empty_claim_description():

    with pytest.raises(ValueError):
        claim_intake_agent.extract_claim("   ")


def test_missing_accident_date(monkeypatch):

    expected = ClaimIntake(
        accident_date=None,
        claim_type="Auto Insurance",
        vehicle_damage=["rear bumper"],
        accident_description="Vehicle hit while parked.",
        missing_information=["Policy number"],
    )

    monkeypatch.setattr(
        claim_intake_agent,
        "get_structured_llm",
        lambda schema: object(),
    )

    monkeypatch.setattr(
        claim_intake_agent,
        "claim_intake_prompt",
        FakePrompt(expected),
    )

    result = claim_intake_agent.extract_claim(
        "My parked car was hit."
    )

    assert result.accident_date is None
    assert "Exact accident date" in result.missing_information
