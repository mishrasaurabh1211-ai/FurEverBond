from fastapi.testclient import TestClient
from backend.app.core.config import settings
from backend.app.main import app

client = TestClient(app)


def test_full_end_to_end_journey(tmp_path, monkeypatch):
    monkeypatch.setattr(settings.paths, "ledger_file", str(tmp_path / "audit_ledger.jsonl"))
    monkeypatch.setattr(settings.paths, "updates_file", str(tmp_path / "updates.jsonl"))
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    # 1. Health check
    r_health = client.get("/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "ok"

    # 2. Match sponsor SP-001 to best pet
    r_match = client.post("/api/match/pets", json={"sponsor_id": "SP-001"})
    assert r_match.status_code == 200
    top_pet_id = r_match.json()[0]["target_id"]
    assert top_pet_id == "PET-001"

    # 3. Submit daily care update & verify avatar transition
    r_upd = client.post(
        f"/api/pets/{top_pet_id}/updates",
        json={
            "meal_completion": 1.0,
            "walk_minutes": 50,
            "rest_hours": 8.5,
            "medication_given": False,
            "health_flag": "normal",
            "caregiver_note": "Energetic walk in the park.",
        },
    )
    assert r_upd.status_code == 200
    assert "not a veterinary" in r_upd.json()["avatar"]["status_caption"].lower()

    # 4. Submit normal + anomalous expense and verify hash chain integrity
    r_norm = client.post(
        "/api/ledger/expenses",
        json={
            "id": "EXP-E2E-1",
            "pet_id": top_pet_id,
            "category": "food",
            "amount_inr": 1800,
            "benchmark_inr": 1900,
            "vendor": "PetCare Mart",
            "receipt_hash": "e2e-norm-001",
            "submitter_id": "CG-001",
        },
    )
    assert r_norm.status_code == 200

    r_anom = client.post(
        "/api/ledger/expenses",
        json={
            "id": "EXP-E2E-2",
            "pet_id": top_pet_id,
            "category": "vet",
            "amount_inr": 9500,
            "benchmark_inr": 1100,
            "vendor": "Unknown Clinic",
            "receipt_hash": "e2e-anom-002",
            "submitter_id": "CG-001",
        },
    )
    assert r_anom.status_code == 200
    assert r_anom.json()["anomaly"]["payout_action"] == "HOLD_FOR_REVIEW"

    r_ledger = client.get("/api/ledger")
    assert r_ledger.status_code == 200
    assert r_ledger.json()["chain_valid"] is True

    # 5. Generate AI fundraising campaign (offline fallback)
    r_camp = client.post("/api/campaigns/generate", json={"pet_id": top_pet_id, "mode": "appeal"})
    assert r_camp.status_code == 200
    assert r_camp.json()["needs_shelter_verification"] is True
