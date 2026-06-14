"""Backend configuration for SleepFocus-AI."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    app_name: str = "SleepFocus-AI Backend"
    app_version: str = "1.0.0"
    app_description: str = "Backend API for the deployable SleepFocus-AI prototype model."

    deployable_model_path: Path = PROJECT_ROOT / "models" / "final" / "deployable_model_bundle.joblib"
    deployable_metadata_path: Path = PROJECT_ROOT / "models" / "final" / "deployable_model_metadata.json"
    deployable_feature_names_path: Path = PROJECT_ROOT / "models" / "final" / "deployable_model_feature_names.json"

    cors_origins: list[str] = field(
        default_factory=lambda: [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ]
    )

    service_disclaimer: str = (
        "This prediction is for educational and research purposes only. "
        "It is not medical diagnosis, clinical advice, or a replacement for healthcare professionals."
    )

    explanation_note: str = (
        "Feature contributions explain this model prediction only and do not imply causal effects."
    )

    uncertainty_note: str = (
        "This range is based on the model's average test error and is not a "
        "guaranteed confidence interval."
    )


def _path_from_env(name: str, default: Path) -> Path:
    value = os.getenv(name)
    if value:
        return Path(value).expanduser().resolve()
    return default


settings = Settings(
    deployable_model_path=_path_from_env(
        "SLEEPFOCUS_MODEL_PATH", Settings.deployable_model_path
    ),
    deployable_metadata_path=_path_from_env(
        "SLEEPFOCUS_METADATA_PATH", Settings.deployable_metadata_path
    ),
    deployable_feature_names_path=_path_from_env(
        "SLEEPFOCUS_FEATURE_NAMES_PATH", Settings.deployable_feature_names_path
    ),
)
