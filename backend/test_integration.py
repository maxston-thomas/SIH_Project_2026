import os
import sys
from pathlib import Path

# Ensure backend root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

# Use SQLite database file for testing if DATABASE_URL is not set
if not os.getenv("DATABASE_URL"):
    os.environ["DATABASE_URL"] = "sqlite:///./sih_safety.db"

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_integration_flow():
    scenarios = [
        {
            "name": "1. Work-at-Height Scenario",
            "payload": {
                "description": "Employee working on elevated roof structure slipped near unprotected edge without safety harness.",
                "report_type": "Hazard Observation"
            },
            "expected_lsr": "Working at Height"
        },
        {
            "name": "2. Suspended-Load Scenario",
            "payload": {
                "description": "Rigger standing under a 2-ton steel beam when the crane winch cable snapped.",
                "report_type": "Incident Report"
            },
            "expected_lsr": "Safe Mechanical Lifting"
        },
        {
            "name": "3. Confined-Space Scenario",
            "payload": {
                "description": "Technician entered confined space storage vessel without atmospheric gas testing and experienced dizziness.",
                "report_type": "Near Miss"
            },
            "expected_lsr": "Confined Space"
        }
    ]

    print("=" * 90)
    print("FASTAPI REST API + DATABASE INTEGRATION TEST (3 SCENARIOS)")
    print("=" * 90)

    created_ids = []

    for item in scenarios:
        name = item["name"]
        payload = item["payload"]
        expected_lsr = item["expected_lsr"]

        print(f"\n>>> Executing Scenario: {name}")
        print(f"POST /reports Payload: \"{payload['description']}\"")

        # 1. Test POST /reports
        post_response = client.post("/reports", json=payload)
        print(f"POST Status Code: {post_response.status_code}")
        assert post_response.status_code == 201, f"Expected 201, got {post_response.status_code}"

        post_data = post_response.json()
        assert post_data["message"] == "Report analyzed and saved successfully"

        report_obj = post_data["report"]
        report_id = report_obj["report_id"]
        created_ids.append(report_id)

        print(f"Generated Report ID : {report_id}")
        print(f"SIF Prediction      : {report_obj['sif_prediction']} (Prob: {report_obj['sif_probability']:.4f})")
        print(f"Hazard Extracted    : {report_obj['hazard']}")
        print(f"Barrier Failure     : {report_obj['barrier_failure']}")
        print(f"Mapped LSR          : {report_obj['life_saving_rule']} (Conf: {report_obj['mapping_confidence']:.4f})")

        # Verify original report text preservation
        assert report_obj["description"] == payload["description"], "Original description text mismatch!"

        # 2. Test GET /reports/{report_id}
        get_single_res = client.get(f"/reports/{report_id}")
        print(f"GET /reports/{report_id} Status Code: {get_single_res.status_code}")
        assert get_single_res.status_code == 200, f"Expected 200, got {get_single_res.status_code}"

        db_report = get_single_res.json()["report"]
        assert db_report["report_id"] == report_id
        assert db_report["description"] == payload["description"]
        assert db_report["sif_prediction"] == report_obj["sif_prediction"]
        assert db_report["life_saving_rule"] == report_obj["life_saving_rule"]
        print(f"GET /reports/{report_id} Verification Passed!")

    # 3. Test GET /reports (List all reports)
    print("\n>>> Testing GET /reports (List All)")
    get_all_res = client.get("/reports")
    assert get_all_res.status_code == 200
    all_reports = get_all_res.json()
    print(f"GET /reports Total Count: {len(all_reports)} reports retrieved.")

    report_ids_in_db = [r["report_id"] for r in all_reports]
    for cid in created_ids:
        assert cid in report_ids_in_db, f"Report {cid} missing from GET /reports list!"

    print("\n" + "=" * 90)
    print("ALL INTEGRATION TESTS PASSED SUCCESSFULLY!")
    print("=" * 90)


if __name__ == "__main__":
    test_integration_flow()
