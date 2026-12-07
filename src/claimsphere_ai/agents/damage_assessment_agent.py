
import base64
import mimetypes
from pathlib import Path

from langchain_core.messages import HumanMessage

from claimsphere_ai.services.llm_service import get_structured_llm
from claimsphere_ai.schemas.damage_schema import DamageAssessment
from claimsphere_ai.services.llm_service import get_vision_structured_llm


SYSTEM_PROMPT = """
You are a Vehicle Damage Assessment Assistant.

Your responsibilities:
1. Identify vehicle components reported as damaged.
2. Identify components visibly damaged in photographs.
3. Describe reported and observed conditions separately.
4. Identify discrepancies between descriptions and photographs.
5. Explain limitations of the assessment.

Rules:
- Never invent damaged components.
- Never assume hidden or internal damage.
- For text assessments, use only customer-provided information.
- For image assessments, report only visually supported observations.
- Use evidence_source:
  customer_report, photograph, or both.
- Set confidence only for visual observations.
- Confidence must be between 0.0 and 1.0.
- Do not estimate repair costs.
- Do not determine claim eligibility.
- Do not approve or reject claims.
- Recommend professional inspection where appropriate.
"""



def assess_vehicle_damage(claim_description: str, reported_damage: list[str] | None = None) -> DamageAssessment:
    """Assess customer-reported vehicle damage using text."""

    structured_llm = get_structured_llm(DamageAssessment)

    reported_damage_text = (
        "\n".join(f"- {part}" for part in reported_damage)
        if reported_damage
        else "No structured damage list was provided."
    )

    response = structured_llm.invoke(
        [
            ("system", SYSTEM_PROMPT),
            (
                "human",
                "Perform a text-only damage assessment.\n"
                "Set assessment_method to 'text'.\n"
                "Set evidence_source to 'customer_report' for every component.\n"
                "Set supporting_images to an empty list because no "
                "photographs were provided.\n\n"
                f"Claim description:\n{claim_description}\n\n"
                f"Structured reported damage:\n{reported_damage_text}\n\n"
                "Use both sources of customer-provided information. "
                "Do not invent damaged components.",
            ),
        ]
    )

    return response



def assess_vehicle_damage_from_image(claim_description: str, image_paths: list[str], reported_damage: list[str] | None = None) -> DamageAssessment:
    """Assess vehicle damage using multiple photographs."""

    if not image_paths:
        raise ValueError("At least one vehicle photograph is required.")

    content = [
        {
            "type": "text",
            
            "text": (
                "Perform a multi-image vehicle damage assessment.\n"
                "Analyse all supplied photographs together.\n"
                "Identify visible damage across different angles.\n"
                "Combine repeated observations of the same component.\n"
                "Do not count the same damage multiple times.\n"
                "Identify additional damaged components not mentioned "
                "by the customer.\n"
                "Do not assume hidden damage.\n"
                "Set assessment_method to 'image'.\n"
                "EVIDENCE SOURCE CLASSIFICATION:\n"
                "Compare every damaged component with the customer's description.\n"
                "Use 'customer_report' if the customer mentioned the component "
                "but photographs do not visibly confirm it.\n"
                "Use 'photograph' if the component is visibly damaged but the "
                "customer did not mention it.\n"
                "Use 'both' if the customer mentioned the component and the "
                "photographs visibly confirm damage to it.\n"
                "Example: If the customer reports the front bumper and bonnet, "
                "and photographs show damage to both, classify both as 'both'.\n"
                "Additional visible damage to the headlamp or fender should be "
                "classified as 'photograph' if not reported by the customer.\n"
                "Do not classify every component as 'photograph'.\n"
                "For each component, populate supporting_images with "
                "the exact photograph labels that support its observation.\n"
                "Use only labels explicitly provided in the input.\n"
                "Do not invent photograph references.\n"
                "If no photograph clearly supports a finding, leave "
                "supporting_images empty.\n\n"
                f"Customer description: {claim_description}\n"
                f"Structured reported damaged components: {reported_damage or []}\n"
                "Use both the customer description and structured reported "
                "components when classifying damage as 'customer_report', "
                "'photograph', or 'both'."
            ),

        }
    ]

    for index, image_path in enumerate(image_paths, start=1):
        path = Path(image_path)

        if not path.is_file():
            raise FileNotFoundError(f"Image not found: {path}")

        mime_type, _ = mimetypes.guess_type(path.name)

        if mime_type not in {"image/jpeg", "image/png", "image/webp"}:
            raise ValueError(f"Unsupported image format: {path.name}")

        image_data = base64.b64encode(
            path.read_bytes()
        ).decode("utf-8")

        content.append({
            "type": "text",
            "text": f"Image reference: Photograph {index} - {path.name}",
        })

        content.append({
            "type": "image_url",
            "image_url": f"data:{mime_type};base64,{image_data}",
        })

    message = HumanMessage(content=content)

    structured_llm = get_vision_structured_llm(DamageAssessment)

    response = structured_llm.invoke([("system", SYSTEM_PROMPT), message])

    return response
