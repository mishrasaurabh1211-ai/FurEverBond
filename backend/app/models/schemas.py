from typing import Any, Literal, Optional
from pydantic import BaseModel, Field


class PetState(BaseModel):
    mood: float = Field(ge=0.0, le=1.0)
    energy: float = Field(ge=0.0, le=1.0)
    appetite: float = Field(ge=0.0, le=1.0)
    health: float = Field(ge=0.0, le=1.0)
    activity: float = Field(ge=0.0, le=1.0)


class Pet(BaseModel):
    id: str
    name: str
    species: str
    breed: str
    age_years: float = Field(ge=0.0)
    weight_kg: float = Field(gt=0.0)
    location: str
    monthly_budget_inr: int = Field(gt=0)
    care_level: Literal["low", "moderate", "high"]
    health_notes: str
    vet_verified: bool
    shelter_name: str
    state: PetState


class Caregiver(BaseModel):
    id: str
    name: str
    location: str
    daily_hours_available: float = Field(ge=0.0)
    experience_years: float = Field(ge=0.0)
    preferred_species: list[str]
    max_care_level: Literal["low", "moderate", "high"]
    kyc_verified: bool
    trust_score: float = Field(ge=0.0, le=1.0)


class Sponsor(BaseModel):
    id: str
    name: str
    location: str
    monthly_budget_inr: int = Field(gt=0)
    preferred_species: list[str]
    preferred_care_level: Literal["low", "moderate", "high"]


class MatchRequest(BaseModel):
    sponsor_id: Optional[str] = None
    pet_id: Optional[str] = None


class MatchResult(BaseModel):
    target_id: str
    target_name: str
    score: float = Field(ge=0.0, le=1.0)
    tier: Literal["Strong", "Moderate", "Low"]
    factor_breakdown: dict[str, float]
    explanation: str


class CareUpdate(BaseModel):
    meal_completion: float = Field(ge=0.0, le=1.0)
    walk_minutes: int = Field(ge=0)
    rest_hours: float = Field(ge=0.0)
    medication_given: bool = False
    health_flag: Literal["normal", "low_energy", "unwell"] = "normal"
    caregiver_note: str = ""
    hours_since_last_update: float = Field(default=12.0, ge=0.0)


class ExpenseRecord(BaseModel):
    id: str
    pet_id: str
    category: str
    amount_inr: float = Field(gt=0.0)
    benchmark_inr: float = Field(gt=0.0)
    vendor: str
    receipt_hash: str
    submitter_id: str = "CG-001"


class LedgerEntry(BaseModel):
    index: int = Field(ge=0)
    timestamp_utc: str
    event_type: Literal[
        "DONATION",
        "EXPENSE_SUBMITTED",
        "EXPENSE_APPROVED",
        "EXPENSE_FLAGGED",
        "PAYOUT_HOLD", "CAREGIVER_VERIFIED", "CAREGIVER_VERIFICATION_REJECTED",
    ]
    actor_role: str
    payload: dict[str, Any]
    prev_hash: str
    entry_hash: str


class CampaignRequest(BaseModel):
    pet_id: str
    mode: Literal["appeal", "social", "summary"] = "appeal"


class CampaignResponse(BaseModel):
    pet_id: str
    title: str
    appeal_text: str
    social_post: str
    used_fallback: bool
    needs_shelter_verification: bool = True

from typing import Literal

CheckStatus = Literal["pending", "pass", "fail"]


class HomeInspection(BaseModel):
    fenced_or_secured: bool
    hazards_cleared: bool
    dedicated_pet_space: bool
    cleanliness_score: float
    video_walkthrough_hash: str
    inspector_id: str
    notes: str = ""


class CaregiverVerification(BaseModel):
    caregiver_id: str
    consent_signed: bool
    kyc_status: CheckStatus = "pending"
    home_check_status: CheckStatus = "pending"
    home_inspection: HomeInspection | None = None
    background_status: CheckStatus = "pending"
    violence_flag: bool = False
    fitness_clearance_status: CheckStatus = "pending"
    medical_clearance_status: CheckStatus = "pending"
    references_verified_count: int = 0
    reviewer_id: str | None = None
    evidence_bundle_hash: str | None = None
    overall_verified: bool = False
