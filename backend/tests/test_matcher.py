from fastapi.testclient import TestClient
from backend.app.core.config import settings
from backend.app.main import app
from backend.app.ml.matcher import rank_caregivers_for_pet, rank_pets_for_sponsor
from backend.app.models.schemas import Caregiver, Pet, PetState, Sponsor

client = TestClient(app)


def _sample_pet() -> Pet:
    return Pet(
        id="PET-T1",
        name="Buddy",
        species="Dog",
        breed="Indie",
        age_years=3.0,
        weight_kg=15.0,
        location="Kolkata",
        monthly_budget_inr=4000,
        care_level="moderate",
        health_notes="Healthy",
        vet_verified=True,
        shelter_name="Test Shelter",
        state=PetState(mood=0.8, energy=0.8, appetite=0.8, health=0.9, activity=0.7),
    )


def test_factor_bounds_and_ranking_order():
    sponsor = Sponsor(
        id="SP-T1",
        name="Test Sponsor",
        location="Kolkata",
        monthly_budget_inr=5000,
        preferred_species=["Dog"],
        preferred_care_level="moderate",
    )
    pets = [
        _sample_pet(),
        _sample_pet().model_copy(
            update={"id": "PET-T2", "species": "Cat", "location": "Bengaluru", "monthly_budget_inr": 8000}
        ),
    ]
    results = rank_pets_for_sponsor(sponsor, pets, settings.matching)
    assert len(results) == 2
    assert results[0].score >= results[1].score
    for res in results:
        assert 0.0 <= res.score <= 1.0
        assert all(0.0 <= v <= 1.0 for v in res.factor_breakdown.values())


def test_unverified_caregiver_gated_to_zero():
    pet = _sample_pet()
    caregivers = [
        Caregiver(
            id="CG-UNV",
            name="Unverified",
            location="Kolkata",
            daily_hours_available=5.0,
            experience_years=5.0,
            preferred_species=["Dog"],
            max_care_level="high",
            kyc_verified=False,
            trust_score=0.99,
        ),
        Caregiver(
            id="CG-VER",
            name="Verified",
            location="Kolkata",
            daily_hours_available=3.0,
            experience_years=3.0,
            preferred_species=["Dog"],
            max_care_level="high",
            kyc_verified=True,
            trust_score=0.90,
        ),
    ]
    results = rank_caregivers_for_pet(pet, caregivers, settings.matching)
    assert results[0].target_id == "CG-VER"
    assert results[1].target_id == "CG-UNV"
    assert results[1].score == 0.0
    assert results[1].factor_breakdown["trust_fit"] == 0.0


def test_match_api_endpoints():
    resp = client.post("/api/match/pets", json={"sponsor_id": "SP-001"})
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) >= 1
    assert data[0]["score"] >= data[-1]["score"]

    resp_404 = client.post("/api/match/pets", json={"sponsor_id": "SP-999"})
    assert resp_404.status_code == 404

    resp_cg = client.post("/api/match/caregivers", json={"pet_id": "PET-001"})
    assert resp_cg.status_code == 200
    assert len(resp_cg.json()) >= 1
