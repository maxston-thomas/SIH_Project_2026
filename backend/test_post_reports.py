import sys
import uuid
from pathlib import Path

# Add backend to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_report():
    print("=" * 70)
    print("TESTING POST /reports ENDPOINT INTEGRATION")
    print("=" * 70)

    sample_payload = {
        "report_id": f"REP-{uuid.uuid4().hex[:6].upper()}",
        "description": "Employee working on elevated roof structure slipped near unprotected edge without safety harness.",
        "report_type": "Hazard Observation",
        "activity": "Roof repair work",
        "location": "Building B - Roof",
        "hazard": "Fall from height",
        "exposure": "Unprotected roof edge",
        "barrier": "Personal Fall Protection",
        "barrier_failure": "Harness not worn",
        "life_saving_rule": "Work at Height"
    }

    print("\n[Sending POST /reports Request]")
    print(f"Payload: {sample_payload}")

    response = client.post("/reports", json=sample_payload)
    print(f"\n[Response Status Code]: {response.status_code}")
    print(f"[Response JSON Payload]:")
    print(response.json())

    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    resp_data = response.json()["report"]
    assert "sif_prediction" in resp_data, "sif_prediction missing"
    assert "sif_probability" in resp_data, "sif_probability missing"

    print("\n" + "=" * 70)
    print("END-TO-END POST /reports TEST SUCCESSFUL!")
    print("=" * 70)

if __name__ == "__main__":
    test_create_report()
