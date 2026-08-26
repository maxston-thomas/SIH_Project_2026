import json
import sys
from pathlib import Path

# Ensure backend root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.services.lsr_mapping_service import map_to_lsr

def main():
    test_cases = [
        {
            "scenario": "1. Work at Height",
            "input": {
                "activity": "Roof repair work",
                "location": "Elevated roof structure",
                "hazard": "Fall from height",
                "exposure": "Unprotected edge without handrails",
                "barrier": "Personal Fall Protection Harness",
                "barrier_failure": "Harness not attached to anchor point",
                "root_cause": "Non-compliance with fall protection procedure"
            }
        },
        {
            "scenario": "2. Energy Isolation",
            "input": {
                "activity": "Pipeline valve repair",
                "location": "Process Unit 4",
                "hazard": "Pressurized steam release",
                "exposure": "Line under pressure",
                "barrier": "Lockout/Tagout (LOTO) and valve isolation",
                "barrier_failure": "Zero energy verification not conducted before unbolting flange",
                "root_cause": "Procedure non-compliance"
            }
        },
        {
            "scenario": "3. Confined Space",
            "input": {
                "activity": "Storage tank internal inspection",
                "location": "Confined vessel T-102",
                "hazard": "Toxic gas / Oxygen deficiency",
                "exposure": "Inspector inside closed tank",
                "barrier": "Atmospheric gas testing and standby attendant",
                "barrier_failure": "No gas testing performed prior to entry",
                "root_cause": "Lack of confined space entry permit"
            }
        },
        {
            "scenario": "4. Lifting / Suspended Load",
            "input": {
                "activity": "Crane hoisting operation",
                "location": "Laydown Yard",
                "hazard": "Suspended load falling",
                "exposure": "Rigger standing beneath 3-ton pipe load",
                "barrier": "Exclusion zone and rigging gear inspection",
                "barrier_failure": "Winch cable snapped and rigger entered exclusion zone",
                "root_cause": "Equipment failure and poor positioning"
            }
        },
        {
            "scenario": "5. Vehicle / Mobile Equipment (Driving)",
            "input": {
                "activity": "Land transportation / driving",
                "location": "Access Road km 14",
                "hazard": "Vehicle rollover",
                "exposure": "Driver traveling at high speed",
                "barrier": "Seatbelt and speed limit compliance",
                "barrier_failure": "Driver not wearing seatbelt while using mobile phone",
                "root_cause": "Distracted driving and speeding"
            }
        },
        {
            "scenario": "6. Vague / Ambiguous Report",
            "input": {
                "activity": "General administrative work",
                "location": "Office breakroom",
                "hazard": "Not specified",
                "exposure": "Not specified",
                "barrier": "Not specified",
                "barrier_failure": "Not specified",
                "root_cause": "Not specified"
            }
        }
    ]

    print("=" * 85)
    print("STANDALONE LSR MAPPING SERVICE TEST (SEMANTIC EMBEDDING RETRIEVAL)")
    print("=" * 85)

    for case in test_cases:
        scenario = case["scenario"]
        info_input = case["input"]

        result = map_to_lsr(info_input)

        print(f"\n--- [{scenario}] ---")
        print("INPUT SAFETY INFO:")
        print(json.dumps(info_input, indent=4))
        print("MAPPED RESULT:")
        print(f"  > Life-Saving Rule : {result['life_saving_rule']}")
        print(f"  > Similarity Score : {result['mapping_confidence']:.4f}")

    print("\n" + "=" * 85)
    print("ALL MAPPING TEST CASES COMPLETED SUCCESSFULLY")
    print("=" * 85)

if __name__ == "__main__":
    main()
