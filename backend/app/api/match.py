import json
from fastapi import APIRouter, HTTPException
from backend.app.core.config import settings
from backend.app.ml.matcher import rank_caregivers_for_pet, rank_pets_for_sponsor
from backend.app.models.schemas import Caregiver, MatchRequest, MatchResult, Pet, Sponsor

router = APIRouter(prefix="/api/match", tags=["Matching"])


def _load_json(filename: str) -> list[dict]:
    path = settings.seed_dir / filename
    return json.loads(path.read_text(encoding="utf-8-sig"))


@router.post("/pets", response_model=list[MatchResult])
def match_pets(req: MatchRequest):
    if not req.sponsor_id:
        raise HTTPException(status_code=400, detail="sponsor_id is required")

    sponsors = [Sponsor.model_validate(s) for s in _load_json("sponsors.json")]
    sponsor = next((s for s in sponsors if s.id == req.sponsor_id), None)
    if not sponsor:
        raise HTTPException(status_code=404, detail=f"Sponsor {req.sponsor_id} not found")

    pets = [Pet.model_validate(p) for p in _load_json("pets.json")]
    return rank_pets_for_sponsor(sponsor, pets, settings.matching)


@router.post("/caregivers", response_model=list[MatchResult])
def match_caregivers(req: MatchRequest):
    if not req.pet_id:
        raise HTTPException(status_code=400, detail="pet_id is required")

    pets = [Pet.model_validate(p) for p in _load_json("pets.json")]
    pet = next((p for p in pets if p.id == req.pet_id), None)
    if not pet:
        raise HTTPException(status_code=404, detail=f"Pet {req.pet_id} not found")

    caregivers = [Caregiver.model_validate(c) for c in _load_json("caregivers.json")]
    return rank_caregivers_for_pet(pet, caregivers, settings.matching)
