
import base64
import mimetypes
from pathlib import Path

from langchain_core.messages import HumanMessage

from claimsphere_ai.services.llm_service import get_vision_structured_llm
from claimsphere_ai.schemas.vehicle_identity_schema import (
    VehicleIdentityAssessment,
)


SYSTEM_PROMPT = """
You are a Vehicle Identity Verification Assistant.

Your task is to examine vehicle photographs and extract
observable vehicle identity information.

For every photograph:
1. Identify the visible registration number, if readable.
2. Assess registration plate readability.
3. Identify manufacturer and model only when visually supported.
4. Describe the observed vehicle colour and body style.
5. Record distinctive visible vehicle features.

Compare all photographs to determine whether they
appear to show the same vehicle.

IMPORTANT RULES:
- Never invent a registration number.
- Never guess unreadable registration characters.
- Use None when information cannot be established.
- Use the exact image references supplied in the input.
- Do not assume two vehicles are identical merely
  because they have the same make, model or colour.
- Do not declare fraud.
- Report observable differences with explanations.
- Use inconclusive when the photographs do not
  provide sufficient evidence for comparison.
- Confidence values are model-generated estimates,
  not calibrated probabilities.
"""


def assess_vehicle_identity(
    image_paths: list[str],
) -> VehicleIdentityAssessment:
    """Analyse multiple photographs for vehicle identity consistency."""

    if not image_paths:
        raise ValueError("At least one vehicle photograph is required.")

    content = [
        {
            "type": "text",
            "text": (
                "Examine all supplied vehicle photographs.\n"
                "Produce one image observation for each photograph.\n"
                "Use the exact image reference provided before each image.\n"
                "Compare visible vehicle characteristics across photographs.\n"
                "Determine whether the images appear to show the same vehicle.\n"
                "Set cross_image_consistency to one of:\n"
                "- consistent\n"
                "- possible_mismatch\n"
                "- inconclusive\n"
                "Do not infer fraud.\n"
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

        image_reference = f"Photograph {index} - {path.name}"

        content.append({
            "type": "text",
            "text": f"Image reference: {image_reference}",
        })

        content.append({
            "type": "image_url",
            "image_url": f"data:{mime_type};base64,{image_data}",
        })

    message = HumanMessage(content=content)

    structured_llm = get_vision_structured_llm(
        VehicleIdentityAssessment
    )

    response = structured_llm.invoke(
        [
            ("system", SYSTEM_PROMPT),
            message,
        ]
    )

    return response
