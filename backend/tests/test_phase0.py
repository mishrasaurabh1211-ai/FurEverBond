from backend.app.core.config import load_settings
from backend.app.models.schemas import (
    CampaignResponse,
    CareUpdate,
    Caregiver,
    ExpenseRecord,
    LedgerEntry,
    Pet,
    PetState,
    Sponsor,
)


def test_load_settings():
    cfg = load_settings()
    weights = cfg.matching.weights
    total = (
        weights.w_budget
        + weights.w_location
        + weights.w_availability
        + weights.w_experience
        + weights.w_species
        + weights.w_care_level
    )
    assert abs(total - 1.0) < 1e-6
    assert 0.0 < cfg.anomaly.isolation_forest_contamination < 0.5


def test_schema_validation():
    state = PetState(mood=0.8, energy=0.7, appetite=0.9, health=0.85, activity=0.6)
    pet = Pet(
        id="PET-TEST",
        name="Milo",
        species="Dog",
        breed="Indie Mix",
        age_years=2.0,
        weight_kg=14.0,
        location="Kolkata",
        monthly_budget_inr=4500,
        care_level="moderate",
        health_notes="Healthy",
        vet_verified=True,
        shelter_name="Test Shelter",
        state=state,
    )
    assert pet.state.mood == 0.8

    cg = Caregiver(
        id="CG-TEST",
        name="Ananya",
        location="Kolkata",
        daily_hours_available=3.0,
        experience_years=4.0,
        preferred_species=["Dog"],
        max_care_level="high",
        kyc_verified=True,
        trust_score=0.9,
    )
    sp = Sponsor(
        id="SP-TEST",
        name="Arjun",
        location="Kolkata",
        monthly_budget_inr=5000,
        preferred_species=["Dog"],
        preferred_care_level="moderate",
    )
    upd = CareUpdate(meal_completion=0.9, walk_minutes=30, rest_hours=8.0)
    exp = ExpenseRecord(
        id="EXP-TEST",
        pet_id=pet.id,
        category="food",
        amount_inr=1800,
        benchmark_inr=1900,
        vendor="PetCare Mart",
        receipt_hash="hash123",
    )
    entry = LedgerEntry(
        index=0,
        timestamp_utc="2027-01-01T00:00:00Z",
        event_type="DONATION",
        actor_role="sponsor",
        payload={"amount_inr": 5000},
        prev_hash="0" * 64,
        entry_hash="a" * 64,
    )
    camp = CampaignResponse(
        pet_id=pet.id,
        title="Help Milo",
        appeal_text="Support Milo's monthly care.",
        social_post="Support Milo today!",
        used_fallback=True,
    )
    assert cg.kyc_verified and sp.monthly_budget_inr == 5000
    assert upd.health_flag == "normal" and exp.amount_inr == 1800
    assert entry.index == 0 and camp.needs_shelter_verification is True
