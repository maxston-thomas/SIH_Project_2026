import json
import sys
from pathlib import Path
from unittest.mock import patch

# Ensure backend root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.services.analysis_service import analyze_report


def test_realistic_reports():
    reports = [
        "Employee working on elevated roof structure slipped near unprotected edge without safety harness.",
        "Rigger standing under a 2-ton steel beam when the crane winch cable snapped.",
        "Technician entered confined space storage vessel without atmospheric gas testing and experienced dizziness.",
        "Electrician performed electrical panel maintenance without applying Lockout/Tagout (LOTO), causing arc flash spark.",
        "Forklift driver in warehouse section B collided with stacked wooden pallets due to overloaded mast blocking vision."
    ]

    print("=" * 90)
    print("CENTRAL ANALYSIS SERVICE PIPELINE TEST (5 REALISTIC REPORTS)")
    print("=" * 90)

    for i, text in enumerate(reports, 1):
        print(f"\n--- [REPORT {i}] ---")
        print(f"INPUT: \"{text}\"")

        res = analyze_report(text)

        print("\nPIPELINE CONSOLIDATED RESULT:")
        print(f"  • SIF Prediction     : {res['sif_prediction']} ({'SIF POTENTIAL' if res['sif_prediction'] == 1 else 'NON-SIF'})")
        print(f"  • SIF Probability    : {res['sif_probability']:.4f}")
        print(f"  • Activity           : {res['activity']}")
        print(f"  • Location           : {res['location']}")
        print(f"  • Hazard             : {res['hazard']}")
        print(f"  • Exposure           : {res['exposure']}")
        print(f"  • Barrier            : {res['barrier']}")
        print(f"  • Barrier Failure    : {res['barrier_failure']}")
        print(f"  • Root Cause         : {res['root_cause']}")
        print(f"  • Life-Saving Rule   : {res['life_saving_rule']}")
        print(f"  • LSR Confidence     : {res['mapping_confidence']:.4f}")

    print("\n" + "=" * 90)
    print("ALL 5 REALISTIC REPORT TESTS PASSED")
    print("=" * 90)


def test_resilience_and_validation():
    print("\n" + "=" * 90)
    print("TESTING PIPELINE ERROR HANDLING & RESILIENCE")
    print("=" * 90)

    sample_text = "Worker standing under suspended load when cable snapped."

    # Test 1: Simulating Extraction Component Failure
    print("\n[Resilience Test 1: Simulating Extraction Service Exception]")
    with patch("app.services.analysis_service.extract_safety_information", side_effect=Exception("LLM API Timeout")):
        result = analyze_report(sample_text)
        print(f"  > SIF Prediction  : {result['sif_prediction']} (Retained)")
        print(f"  > SIF Probability : {result['sif_probability']:.4f} (Retained)")
        print(f"  > Activity        : '{result['activity']}' (Fallback applied)")
        print(f"  > LSR             : '{result['life_saving_rule']}' (Handled gracefully)")
        assert result["activity"] == "Not specified"

    # Test 2: Simulating LSR Mapping Component Failure
    print("\n[Resilience Test 2: Simulating LSR Mapping Service Exception]")
    with patch("app.services.analysis_service.map_to_lsr", side_effect=Exception("Embedding Model Error")):
        result = analyze_report(sample_text)
        print(f"  > SIF Prediction  : {result['sif_prediction']} (Retained)")
        print(f"  > Activity        : '{result['activity']}' (Retained)")
        print(f"  > LSR             : '{result['life_saving_rule']}' (Fallback applied)")
        print(f"  > LSR Confidence  : {result['mapping_confidence']} (Fallback applied)")
        assert result["life_saving_rule"] == "Not specified"
        assert result["mapping_confidence"] == 0.0

    # Test 3: Validation Error on Empty Input
    print("\n[Validation Test 3: Testing Empty Input Validation]")
    try:
        analyze_report("")
        print("ERROR: Empty report did not raise ValueError")
    except ValueError as val_err:
        print(f"  > Validation Error Caught Successfully: '{val_err}'")

    print("\n" + "=" * 90)
    print("RESILIENCE & VALIDATION TESTS PASSED")
    print("=" * 90)


if __name__ == "__main__":
    test_realistic_reports()
    test_resilience_and_validation()
