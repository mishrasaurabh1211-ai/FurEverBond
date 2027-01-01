import json
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.app.core.config import settings
from backend.app.ml.avatar_state import AvatarSummary, transition_pet_state
from backend.app.models.schemas import CareUpdate, Pet, PetState

router = APIRouter(prefix="/api/pets", tags=["Pets & Avatar"])


class CareUpdateResponse(BaseModel):
    pet_id: str
    previous_state: PetState
    new_state: PetState
    avatar: AvatarSummary


def _load_pets() -> list[Pet]:
    path = settings.seed_dir / "pets.json"
    raw = json.loads(path.read_text(encoding="utf-8-sig"))
    return [Pet.model_validate(p) for p in raw]


def _load_updates_for_pet(pet_id: str) -> list[dict]:
    if not settings.updates_file.exists():
        return []
    records = []
    for line in settings.updates_file.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        if item.get("pet_id") == pet_id:
            records.append(item)
    return records


def _get_latest_state(pet: Pet) -> PetState:
    history = _load_updates_for_pet(pet.id)
    if history:
        return PetState.model_validate(history[-1]["new_state"])
    return pet.state


@router.get("", response_model=list[Pet])
def list_pets():
    pets = _load_pets()
    for p in pets:
        p.state = _get_latest_state(p)
    return pets


@router.get("/{pet_id}", response_model=Pet)
def get_pet(pet_id: str):
    pets = _load_pets()
    pet = next((p for p in pets if p.id == pet_id), None)
    if not pet:
        raise HTTPException(status_code=404, detail=f"Pet {pet_id} not found")
    pet.state = _get_latest_state(pet)
    return pet


@router.post("/{pet_id}/updates", response_model=CareUpdateResponse)
def submit_care_update(pet_id: str, update: CareUpdate):
    pets = _load_pets()
    pet = next((p for p in pets if p.id == pet_id), None)
    if not pet:
        raise HTTPException(status_code=404, detail=f"Pet {pet_id} not found")

    prev_state = _get_latest_state(pet)
    new_state, summary = transition_pet_state(prev_state, update, settings.avatar)

    settings.updates_file.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "pet_id": pet_id,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "update": update.model_dump(),
        "previous_state": prev_state.model_dump(),
        "new_state": new_state.model_dump(),
        "avatar": summary.model_dump(),
    }
    with settings.updates_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")

    return CareUpdateResponse(
        pet_id=pet_id,
        previous_state=prev_state,
        new_state=new_state,
        avatar=summary,
    )


@router.get("/{pet_id}/updates")
def get_care_updates(pet_id: str):
    return _load_updates_for_pet(pet_id)
