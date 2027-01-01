from pathlib import Path
import yaml
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parents[3]
CONFIG_PATH = BASE_DIR / "configs" / "app.yaml"


class PathsConfig(BaseModel):
    seed_dir: str
    ledger_file: str
    updates_file: str


class MatchingWeights(BaseModel):
    w_budget: float = Field(ge=0.0, le=1.0)
    w_location: float = Field(ge=0.0, le=1.0)
    w_availability: float = Field(ge=0.0, le=1.0)
    w_experience: float = Field(ge=0.0, le=1.0)
    w_species: float = Field(ge=0.0, le=1.0)
    w_care_level: float = Field(ge=0.0, le=1.0)


class MatchingTiers(BaseModel):
    strong_min: float
    moderate_min: float


class LocationScores(BaseModel):
    exact_city: float
    same_state: float
    remote: float


class MatchingConfig(BaseModel):
    weights: MatchingWeights
    tiers: MatchingTiers
    location_scores: LocationScores


class AvatarConfig(BaseModel):
    meal_mood_gain: float
    meal_appetite_gain: float
    walk_energy_boost: float
    walk_activity_boost: float
    walk_target_minutes: int
    rest_target_hours: float
    medication_health_gain: float
    low_energy_penalty: float
    unwell_health_penalty: float
    unwell_mood_penalty: float
    unwell_energy_penalty: float
    stale_update_hours: int


class AnomalyConfig(BaseModel):
    isolation_forest_contamination: float = Field(gt=0.0, lt=0.5)
    random_state: int
    max_benchmark_ratio: float


class LLMConfig(BaseModel):
    model_name: str
    fallback_enabled: bool


class Settings(BaseModel):
    paths: PathsConfig
    matching: MatchingConfig
    avatar: AvatarConfig
    anomaly: AnomalyConfig
    llm: LLMConfig

    @property
    def seed_dir(self) -> Path:
        return BASE_DIR / self.paths.seed_dir

    @property
    def ledger_file(self) -> Path:
        return BASE_DIR / self.paths.ledger_file

    @property
    def updates_file(self) -> Path:
        return BASE_DIR / self.paths.updates_file


def load_settings(config_path: Path = CONFIG_PATH) -> Settings:
    raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    settings = Settings.model_validate(raw)
    settings.seed_dir.mkdir(parents=True, exist_ok=True)
    settings.ledger_file.parent.mkdir(parents=True, exist_ok=True)
    return settings


settings = load_settings()
