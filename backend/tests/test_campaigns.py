from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_generate_campaign_offline_fallback(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    resp = client.post("/api/campaigns/generate", json={"pet_id": "PET-001", "mode": "appeal"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["pet_id"] == "PET-001"
    assert "Milo" in data["appeal_text"]
    assert "Paws & Care Shelter Kolkata" in data["appeal_text"]
    assert "4,500" in data["appeal_text"]
    assert data["used_fallback"] is True
    assert data["needs_shelter_verification"] is True


def test_summarize_updates_endpoint():
    resp = client.post("/api/campaigns/summarize-updates/PET-001")
    assert resp.status_code == 200
    data = resp.json()
    assert data["pet_id"] == "PET-001"
    assert data["needs_shelter_verification"] is True

    resp_404 = client.post("/api/campaigns/generate", json={"pet_id": "PET-999"})
    assert resp_404.status_code == 404
