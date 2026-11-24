
from sqlalchemy.orm import Session

from claimsphere_ai.database.models import Policy


def get_policy_by_number(
    session: Session,
    policy_number: str,
) -> Policy | None:
    """
    Retrieve a policy using its unique policy number.
    Returns None if the policy does not exist.
    """

    return (
        session.query(Policy)
        .filter(Policy.policy_number == policy_number)
        .first()
    )

from datetime import date


def check_policy_validity(
    policy: Policy,
    accident_date: date,
) -> bool:
    """
    Check whether the accident date falls within
    the policy's coverage period.
    """

    return (
        policy.start_date
        <= accident_date
        <= policy.end_date
    )

def get_policy_coverages(policy: Policy) -> list:
    """
    Retrieve all coverage details associated with a policy.
    """

    return policy.coverages


def get_policy_exclusions(policy: Policy) -> list:
    """
    Retrieve all exclusions associated with a policy.
    """

    return policy.exclusions



from claimsphere_ai.schemas.policy_schema import (
    CoverageDetail,
    ExclusionDetail,
    PolicyVerificationResult,
)


def verify_policy(
    session: Session,
    policy_number: str,
    accident_date: date,
) -> PolicyVerificationResult:

    policy = get_policy_by_number(session, policy_number)

    if policy is None:
        return PolicyVerificationResult(
            policy_found=False,
            accident_date=accident_date,
            policy_valid_on_accident_date=False,
            verification_message="Policy number not found in database.",
        )

    is_valid = check_policy_validity(policy, accident_date)

    coverages = [
        CoverageDetail(
            coverage_name=item.coverage_name,
            coverage_limit=item.coverage_limit,
            deductible=item.deductible or 0,
        )
        for item in get_policy_coverages(policy)
    ]

    exclusions = [
        ExclusionDetail(
            exclusion_name=item.exclusion_name,
            description=item.description,
        )
        for item in get_policy_exclusions(policy)
    ]

    return PolicyVerificationResult(
        policy_found=True,
        policy_number=policy.policy_number,
        customer_name=policy.customer.full_name,
        vehicle_registration=policy.vehicle.registration_number,
        policy_type=policy.policy_type,
        insurer_name=policy.insurer_name,
        start_date=policy.start_date,
        end_date=policy.end_date,
        accident_date=accident_date,
        policy_valid_on_accident_date=is_valid,
        sum_insured=policy.sum_insured,
        coverages=coverages,
        exclusions=exclusions,
        verification_message=(
            "Accident date falls within the policy period."
            if is_valid
            else "Accident date falls outside the policy period."
        ),
    )
