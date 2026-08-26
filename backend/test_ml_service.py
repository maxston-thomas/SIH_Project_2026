import sys
from pathlib import Path

# Add backend directory to sys.path so app module can be imported
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.services.ml_service import predict_sif

def main():
    sample_reports = [
        "Worker was standing under an unsecured suspended load when the winch cable snapped.",
        "Minor spill of water near the water cooler in the office breakroom. Cleaned immediately with a mop.",
        "Employee fell from 15ft scaffolding while working without fall protection harness attached."
    ]

    print("=" * 70)
    print("SIF INFERENCE SERVICE TEST")
    print("=" * 70)

    for i, report in enumerate(sample_reports, 1):
        result = predict_sif(report)
        print(f"\n[Sample {i}]")
        print(f"Report Text    : {report}")
        print(f"Prediction     : {result['sif_prediction']} ({'SIF POTENTIAL' if result['sif_prediction'] == 1 else 'NON-SIF'})")
        print(f"SIF Probability: {result['sif_probability']:.4f}")
        print(f"Return Dict    : {result}")

    print("\n" + "=" * 70)
    print("TEST COMPLETED SUCCESSFULLY")
    print("=" * 70)

if __name__ == "__main__":
    main()
