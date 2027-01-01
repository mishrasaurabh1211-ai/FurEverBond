import json
from fastapi import APIRouter, HTTPException
from backend.app.core.config import settings
from backend.app.models.schemas import CampaignRequest, CampaignResponse, Pet
from backend.app.services.llm_service import generate_campaign_copy, summarize_care_updates

router = APIRouter(prefix="/api/campaigns", tags=["AI Campaigns & Summaries"])


def _load_pet(pet_id: str) -> Pet:
    raw = json.loads((settings.seed_dir / "pets.json").read_text(encoding="utf-8-sig"))
    pet = next((Pet.model_validate(p) for p in raw if p["id"] == pet_id), None)
    if not pet:
        raise HTTPException(status_code=404, detail=f"Pet {pet_id} not found")
    return pet


def _load_updates_for_pet(pet_id: str) -> list[dict]:
    if not settings.updates_file.exists():
        return []
    out = []
    for line in settings.updates_file.read_text(encoding="utf-8").splitlines():
        if line.strip():
            item = json.loads(line)
            if item.get("pet_id") == pet_id:
                out.append(item)
    return out


@router.post("/generate", response_model=CampaignResponse)
def generate_campaign(req: CampaignRequest):
    pet = _load_pet(req.pet_id)
    return generate_campaign_copy(pet, req.mode, settings.llm)


@router.post("/summarize-updates/{pet_id}")
def summarize_updates(pet_id: str):
    pet = _load_pet(pet_id)
    updates = _load_updates_for_pet(pet_id)
    return summarize_care_updates(pet, updates, settings.llm)
