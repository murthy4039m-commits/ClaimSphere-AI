from claimsphere_ai.services.llm_service import (
    get_vision_structured_llm,
)
from claimsphere_ai.schemas.vehicle_identity_schema import (
    VehicleIdentityAssessment,
)

vision_llm = get_vision_structured_llm(
    VehicleIdentityAssessment
)

print("Vision fallback configuration created successfully!")
print("Primary: gemini-3.8-flash")
print("Fallback 1: gemini-3.5-flash-lite")
print("Fallback 2: gemini-3.1-flash-lite")