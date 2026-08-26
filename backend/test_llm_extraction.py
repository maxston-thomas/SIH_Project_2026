import json
import sys
from pathlib import Path

# Ensure backend root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.services.llm_extraction_service import extract_safety_information, SafetyExtractionSchema

def main():
    test_reports = [
        "Employee working on elevated roof structure slipped near unprotected edge without safety harness.",
        "Rigger standing under a 2-ton steel beam when the crane winch cable snapped.",
        "Technician entered confined space storage vessel without atmospheric gas testing and experienced dizziness.",
        "Electrician performed electrical panel maintenance without applying Lockout/Tagout (LOTO), causing arc flash spark.",
        "Forklift driver in warehouse section B collided with stacked wooden pallets due to overloaded mast blocking vision."
    ]

    print("=" * 80)
    print("STRUCTURED SAFETY INFORMATION EXTRACTION SERVICE TEST (5 REPORTS)")
    print("=" * 80)

    for i, text in enumerate(test_reports, 1):
        print(f"\n--- [TEST CASE {i}] ---")
        print(f"INPUT TEXT: \"{text}\"")

        # Call extraction function
        extracted_result = extract_safety_information(text)

        # Validate schema compliance
        validated = SafetyExtractionSchema.model_validate(extracted_result)

        print("STRUCTURED OUTPUT (JSON):")
        print(json.dumps(extracted_result, indent=4))
        print(f"VALIDATION STATUS: Schema compliant ({len(extracted_result)} fields verified)")

    print("\n" + "=" * 80)
    print("ALL 5 TEST CASES COMPLETED SUCCESSFULLY")
    print("=" * 80)

if __name__ == "__main__":
    main()
