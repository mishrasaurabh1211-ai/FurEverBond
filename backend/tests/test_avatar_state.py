from fastapi.testclient import TestClient
from backend.app.core.config import settings
from backend.app.main import app
from backend.app.ml.avatar_state import transition_pet_state
from backend.app.models.schemas import CareUpdate, PetState

client = TestClient(app)


def test_normal_update_improves_state_and_has_disclaimer():
    s0 = PetState(mood=0.7, energy=0.65, appetite=0.7, health=0.8, activity=0.6)
    upd = CareUpdate(
        meal_completion=1.0,
        walk_minutes=60,
        rest_hours=9.0,
        medication_given=True,
        health_flag="normal",
    )
    s1, summary = transition_pet_state(s0, upd, settings.avatar)
    assert s1.mood > s0.mood
    assert s1.appetite > s0.appetite
    assert s1.activity > s0.activity
    assert "not a veterinary" in summary.status_caption.lower()
    assert not summary.is_stale_update


def test_unwell_update_lowers_health_and_flags_attention():
    s0 = PetState(mood=0.8, energy=0.8, appetite=0.8, health=0.8, activity=0.7)
    upd = CareUpdate(
        meal_completion=0.2,
        walk_minutes=0,
        rest_hours=4.0,
        medication_given=False,
        health_flag="unwell",
        hours_since_last_update=48.0,
    )
    s1, summary = transition_pet_state(s0, upd, settings.avatar)
    assert s1.health < s0.health
    assert s1.energy < s0.energy
    assert summary.avatar_mood_label == "needs_attention"
    assert summary.is_stale_update is True
    for val in s1.model_dump().values():
        assert 0.0 <= val <= 1.0


def test_pets_api_update_round_trip(tmp_path, monkeypatch):
    tmp_updates = tmp_path / "updates.jsonl"
    monkeypatch.setattr(settings.paths, "updates_file", str(tmp_updates))

    r_list = client.get("/api/pets")
    assert r_list.status_code == 200
    assert len(r_list.json()) >= 1

    r_upd = client.post(
        "/api/pets/PET-001/updates",
        json={
            "meal_completion": 0.9,
            "walk_minutes": 45,
            "rest_hours": 8.0,
            "medication_given": False,
            "health_flag": "normal",
            "caregiver_note": "Playful morning walk",
        },
    )
    assert r_upd.status_code == 200
    body = r_upd.json()
    assert body["pet_id"] == "PET-001"
    assert "avatar" in body

    r_hist = client.get("/api/pets/PET-001/updates")
    assert r_hist.status_code == 200
    assert len(r_hist.json()) == 1
