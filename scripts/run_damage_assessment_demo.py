
from claimsphere_ai.agents.damage_assessment_agent import (
    assess_vehicle_damage,
)


claim_description = """
My Maruti Suzuki Swift met with an accident on
15 June 2026.

The front bumper and bonnet were damaged.
"""


result = assess_vehicle_damage(claim_description)


print("\n===== CLAIMSPHERE DAMAGE ASSESSMENT =====")

print("\nDAMAGE SUMMARY:")
print(result.damage_summary)

print("\nDAMAGED COMPONENTS:")

for item in result.vehicle_components:
    print(f"\nComponent: {item.component}")
    print(f"Reported Condition: {item.reported_condition}")
    print(
        f"Visual Inspection Required: "
        f"{item.requires_visual_inspection}"
    )

print("\nASSESSMENT BASIS:")
print(result.assessment_basis)

print("\nLIMITATIONS:")
for limitation in result.limitations:
    print(f"- {limitation}")
