from fastapi.testclient import TestClient
from backend.app.core.config import settings
from backend.app.main import app

client = TestClient(app)


def test_caregiver_verification_pass_and_reject(tmp_path, monkeypatch):
    monkeypatch.setattr(settings.paths, "ledger_file", str(tmp_path / "audit_ledger.jsonl"))
    monkeypatch.setattr(settings.paths, "updates_file", str(tmp_path / "updates.jsonl"))

    valid_payload = {
        "caregiver_id": "CG-001",
        "consent_signed": True,
        "kyc_status": "pass",
        "home_check_status": "pass",
        "home_inspection": {
            "fenced_or_secured": True,
            "hazards_cleared": True,
            "dedicated_pet_space": True,
            "cleanliness_score": 0.9,
            "video_walkthrough_hash": "vid-sha256-001",
            "inspector_id": "INSP-01",
            "notes": "Secure balcony, clean indoor corner.",
        },
        "background_status": "pass",
        "violence_flag": False,
        "fitness_clearance_status": "pass",
        "medical_clearance_status": "pass",
        "references_verified_count": 2,
        "reviewer_id": "ADMIN-01",
        "evidence_bundle_hash": "bundle-001",
    }
    r_ok = client.post("/api/verification/submit", json=valid_payload)
    assert r_ok.status_code == 200
    assert r_ok.json()["overall_verified"] is True

    # Self-approval must be blocked
    self_approve = {**valid_payload, "reviewer_id": "CG-001"}
    r_self = client.post("/api/verification/submit", json=self_approve)
    assert r_self.status_code == 400

    # Violence flag must fail verification
    flagged = {**valid_payload, "caregiver_id": "CG-002", "violence_flag": True}
    r_fail = client.post("/api/verification/submit", json=flagged)
    assert r_fail.status_code == 200
    assert r_fail.json()["overall_verified"] is False
    assert any("violence" in reason.lower() for reason in r_fail.json()["failure_reasons"])
