from pydantic import BaseModel
from backend.app.core.config import AvatarConfig
from backend.app.models.schemas import CareUpdate, PetState


class AvatarSummary(BaseModel):
    avatar_mood_label: str
    visual_state_key: str
    is_stale_update: bool
    status_caption: str


def _clamp(val: float) -> float:
    return round(min(1.0, max(0.0, val)), 4)


def transition_pet_state(
    current: PetState, update: CareUpdate, cfg: AvatarConfig
) -> tuple[PetState, AvatarSummary]:
    mood = current.mood
    energy = current.energy
    appetite = current.appetite
    health = current.health
    activity = current.activity

    # Meal impact
    appetite += (update.meal_completion - 0.5) * 2.0 * cfg.meal_appetite_gain
    mood += (update.meal_completion - 0.5) * 2.0 * cfg.meal_mood_gain

    # Walk / physical activity impact
    walk_ratio = min(1.5, update.walk_minutes / max(1, cfg.walk_target_minutes))
    activity += (walk_ratio - 0.5) * cfg.walk_activity_boost
    energy += (walk_ratio - 0.5) * cfg.walk_energy_boost

    # Rest impact
    rest_ratio = update.rest_hours / max(1.0, cfg.rest_target_hours)
    if rest_ratio >= 0.9:
        energy += 0.04
    elif rest_ratio < 0.6:
        energy -= 0.08

    # Medication impact
    if update.medication_given:
        health += cfg.medication_health_gain

    # Health flag impact
    if update.health_flag == "low_energy":
        energy -= cfg.low_energy_penalty
        activity -= cfg.low_energy_penalty * 0.5
    elif update.health_flag == "unwell":
        health -= cfg.unwell_health_penalty
        mood -= cfg.unwell_mood_penalty
        energy -= cfg.unwell_energy_penalty

    next_state = PetState(
        mood=_clamp(mood),
        energy=_clamp(energy),
        appetite=_clamp(appetite),
        health=_clamp(health),
        activity=_clamp(activity),
    )

    is_stale = update.hours_since_last_update > cfg.stale_update_hours

    if update.health_flag == "unwell" or next_state.health < 0.45:
        mood_label = "needs_attention"
        visual_key = "avatar_low_energy_alert"
    elif next_state.energy >= 0.78 and next_state.mood >= 0.75:
        mood_label = "energetic"
        visual_key = "avatar_energetic"
    elif next_state.mood >= 0.65:
        mood_label = "cheerful"
        visual_key = "avatar_cheerful"
    elif next_state.energy >= 0.45:
        mood_label = "relaxed"
        visual_key = "avatar_relaxed"
    else:
        mood_label = "tired"
        visual_key = "avatar_tired"

    stale_note = " Update overdue — shelter check-in recommended." if is_stale else ""
    caption = (
        f"Avatar state: {mood_label.replace('_', ' ')}. "
        f"This reflects caregiver-reported observations only and is not a veterinary assessment or medical diagnosis."
        f"{stale_note}"
    )

    summary = AvatarSummary(
        avatar_mood_label=mood_label,
        visual_state_key=visual_key,
        is_stale_update=is_stale,
        status_caption=caption,
    )
    return next_state, summary
