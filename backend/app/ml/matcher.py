from typing import Iterable
from backend.app.core.config import MatchingConfig
from backend.app.models.schemas import Caregiver, MatchResult, Pet, Sponsor

_CARE_LEVEL_RANK = {"low": 1, "moderate": 2, "high": 3}
_REQUIRED_HOURS = {"low": 1.5, "moderate": 2.5, "high": 4.0}
_STATE_MAP = {
    "kolkata": "west bengal",
    "howrah": "west bengal",
    "bengaluru": "karnataka",
    "ranchi": "jharkhand",
}


def _location_score(loc_a: str, loc_b: str, cfg: MatchingConfig) -> float:
    a, b = loc_a.strip().lower(), loc_b.strip().lower()
    if a == b:
        return cfg.location_scores.exact_city
    if _STATE_MAP.get(a) and _STATE_MAP.get(a) == _STATE_MAP.get(b):
        return cfg.location_scores.same_state
    return cfg.location_scores.remote


def _tier(score: float, cfg: MatchingConfig) -> str:
    if score >= cfg.tiers.strong_min:
        return "Strong"
    if score >= cfg.tiers.moderate_min:
        return "Moderate"
    return "Low"


def _budget_fit(sponsor_budget: int, pet_budget: int) -> float:
    if sponsor_budget >= pet_budget:
        return 1.0
    return round(max(0.0, sponsor_budget / pet_budget), 4)


def _species_fit(species: str, preferred_species: Iterable[str]) -> float:
    prefs = {s.strip().lower() for s in preferred_species}
    return 1.0 if species.strip().lower() in prefs else 0.25


def _care_level_fit(actual_level: str, target_level: str) -> float:
    actual = _CARE_LEVEL_RANK.get(actual_level, 1)
    target = _CARE_LEVEL_RANK.get(target_level, 1)
    if actual >= target:
        return 1.0
    return 0.5 if (target - actual) == 1 else 0.2


def _availability_fit(daily_hours: float, care_level: str) -> float:
    needed = _REQUIRED_HOURS.get(care_level, 2.0)
    return round(min(1.0, max(0.0, daily_hours / needed)), 4)


def _experience_fit(experience_years: float, care_level: str) -> float:
    target_years = {"low": 1.0, "moderate": 2.0, "high": 4.0}.get(care_level, 2.0)
    return round(min(1.0, max(0.0, experience_years / target_years)), 4)


def _build_explanation(tier: str, target_name: str, breakdown: dict[str, float]) -> str:
    strengths = [k.replace("_", " ") for k, v in breakdown.items() if v >= 0.8]
    gaps = [k.replace("_", " ") for k, v in breakdown.items() if v < 0.6]
    parts = [f"{tier} match with {target_name}."]
    if strengths:
        parts.append("Strong on: " + ", ".join(strengths[:3]) + ".")
    if gaps:
        parts.append("Watch: " + ", ".join(gaps[:2]) + ".")
    return " ".join(parts)


def compute_sponsor_pet_match(
    sponsor: Sponsor, pet: Pet, cfg: MatchingConfig
) -> MatchResult:
    w = cfg.weights
    breakdown = {
        "budget_fit": _budget_fit(sponsor.monthly_budget_inr, pet.monthly_budget_inr),
        "location_fit": _location_score(sponsor.location, pet.location, cfg),
        "species_fit": _species_fit(pet.species, sponsor.preferred_species),
        "care_level_fit": _care_level_fit(sponsor.preferred_care_level, pet.care_level),
    }
    raw_weights = {
        "budget_fit": w.w_budget,
        "location_fit": w.w_location,
        "species_fit": w.w_species,
        "care_level_fit": w.w_care_level,
    }
    denom = sum(raw_weights.values())
    score = sum(breakdown[k] * raw_weights[k] for k in breakdown) / denom
    score = round(min(1.0, max(0.0, score)), 4)
    tier = _tier(score, cfg)

    return MatchResult(
        target_id=pet.id,
        target_name=pet.name,
        score=score,
        tier=tier,
        factor_breakdown=breakdown,
        explanation=_build_explanation(tier, pet.name, breakdown),
    )


def compute_caregiver_pet_match(
    caregiver: Caregiver, pet: Pet, cfg: MatchingConfig
) -> MatchResult:
    w = cfg.weights
    trust_gate = caregiver.trust_score if caregiver.kyc_verified else 0.0
    breakdown = {
        "location_fit": _location_score(caregiver.location, pet.location, cfg),
        "availability_fit": _availability_fit(caregiver.daily_hours_available, pet.care_level),
        "experience_fit": _experience_fit(caregiver.experience_years, pet.care_level),
        "species_fit": _species_fit(pet.species, caregiver.preferred_species),
        "care_level_fit": _care_level_fit(caregiver.max_care_level, pet.care_level),
        "trust_fit": round(trust_gate, 4),
    }
    raw_weights = {
        "location_fit": w.w_location,
        "availability_fit": w.w_availability,
        "experience_fit": w.w_experience,
        "species_fit": w.w_species,
        "care_level_fit": w.w_care_level,
        "trust_fit": w.w_budget,
    }
    denom = sum(raw_weights.values())
    score = sum(breakdown[k] * raw_weights[k] for k in breakdown) / denom
    if not caregiver.kyc_verified:
        score = 0.0
    score = round(min(1.0, max(0.0, score)), 4)
    tier = _tier(score, cfg)

    return MatchResult(
        target_id=caregiver.id,
        target_name=caregiver.name,
        score=score,
        tier=tier,
        factor_breakdown=breakdown,
        explanation=(
            f"Low match with {caregiver.name}. KYC verification required before matching."
            if not caregiver.kyc_verified
            else _build_explanation(tier, caregiver.name, breakdown)
        ),
    )


def rank_pets_for_sponsor(
    sponsor: Sponsor, pets: list[Pet], cfg: MatchingConfig
) -> list[MatchResult]:
    results = [compute_sponsor_pet_match(sponsor, pet, cfg) for pet in pets]
    return sorted(results, key=lambda r: r.score, reverse=True)


def rank_caregivers_for_pet(
    pet: Pet, caregivers: list[Caregiver], cfg: MatchingConfig
) -> list[MatchResult]:
    results = [compute_caregiver_pet_match(cg, pet, cfg) for cg in caregivers]
    return sorted(results, key=lambda r: r.score, reverse=True)
