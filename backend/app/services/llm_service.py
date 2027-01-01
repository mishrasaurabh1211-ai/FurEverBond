import json
import os
from backend.app.core.config import LLMConfig
from backend.app.models.schemas import CampaignResponse, Pet


def _fallback_campaign(pet: Pet, mode: str) -> CampaignResponse:
    title = f"Sponsor {pet.name}: {pet.breed} in {pet.location}"
    appeal_text = (
        f"{pet.name} is a {pet.age_years}-year-old {pet.breed} ({pet.species}) currently supported by "
        f"{pet.shelter_name} in {pet.location}. Monthly care requires INR {pet.monthly_budget_inr:,} "
        f"for food, routine check-ups, and {pet.care_level}-level daily care. "
        f"Vet-verified note: {pet.health_notes}."
    )
    social_post = (
        f"Meet {pet.name}! A {pet.breed} cared for by {pet.shelter_name} ({pet.location}). "
        f"Your recurring sponsorship of INR {pet.monthly_budget_inr:,}/month keeps {pet.name} fed, "
        f"safe, and supported with transparent updates. #FurEverBond #PetSponsorship"
    )
    if mode == "summary":
        appeal_text = (
            f"Summary for {pet.name} ({pet.id}): {pet.care_level.title()}-level care, "
            f"INR {pet.monthly_budget_inr:,}/month budget managed by {pet.shelter_name}. "
            f"Current reported status: {pet.health_notes}."
        )
    return CampaignResponse(
        pet_id=pet.id,
        title=title,
        appeal_text=appeal_text,
        social_post=social_post,
        used_fallback=True,
        needs_shelter_verification=True,
    )


def generate_campaign_copy(pet: Pet, mode: str, cfg: LLMConfig) -> CampaignResponse:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        if cfg.fallback_enabled:
            return _fallback_campaign(pet, mode)
        raise RuntimeError("GEMINI_API_KEY is not set and fallback is disabled.")

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        prompt = (
            f"Write fundraising copy (mode={mode}) for a pet sponsorship platform called FurEverBond.\n"
            f"Use ONLY these verified facts—do not invent medical claims:\n"
            f"- Name: {pet.name} ({pet.species}, {pet.breed}, {pet.age_years} yrs)\n"
            f"- Location: {pet.location}\n"
            f"- Shelter: {pet.shelter_name}\n"
            f"- Monthly budget: INR {pet.monthly_budget_inr}\n"
            f"- Care level: {pet.care_level}\n"
            f"- Health notes: {pet.health_notes}\n\n"
            f'Return strict JSON with keys: "title", "appeal_text", "social_post".'
        )
        response = client.models.generate_content(
            model=cfg.model_name,
            contents=prompt,
        )
        text = (response.text or "").strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
        data = json.loads(text)
        return CampaignResponse(
            pet_id=pet.id,
            title=data["title"],
            appeal_text=data["appeal_text"],
            social_post=data["social_post"],
            used_fallback=False,
            needs_shelter_verification=True,
        )
    except Exception:
        if cfg.fallback_enabled:
            return _fallback_campaign(pet, mode)
        raise


def summarize_care_updates(pet: Pet, updates: list[dict], cfg: LLMConfig) -> dict:
    if not updates:
        return {
            "pet_id": pet.id,
            "summary": f"No caregiver updates have been submitted for {pet.name} yet.",
            "highlights": [],
            "used_fallback": True,
            "needs_shelter_verification": True,
        }

    notes = [
        u.get("update", {}).get("caregiver_note", "").strip()
        for u in updates
        if u.get("update", {}).get("caregiver_note", "").strip()
    ]
    avg_walk = sum(u.get("update", {}).get("walk_minutes", 0) for u in updates) / len(updates)
    avg_meal = sum(u.get("update", {}).get("meal_completion", 0.0) for u in updates) / len(updates)
    latest_mood = updates[-1].get("avatar", {}).get("avatar_mood_label", "unknown")

    highlights = [
        f"Total updates logged: {len(updates)}",
        f"Average meal completion: {avg_meal * 100:.0f}%",
        f"Average walk duration: {avg_walk:.0f} mins",
        f"Latest observed avatar state: {latest_mood.replace('_', ' ')}",
    ]
    if notes:
        highlights.append(f"Latest note: {notes[-1]}")

    return {
        "pet_id": pet.id,
        "summary": (
            f"{pet.name} has {len(updates)} logged update(s). "
            f"Average meal completion is {avg_meal * 100:.0f}% and average walk time is {avg_walk:.0f} minutes. "
            f"This summary reflects caregiver-reported observations only and is not a veterinary assessment."
        ),
        "highlights": highlights,
        "used_fallback": True,
        "needs_shelter_verification": True,
    }
