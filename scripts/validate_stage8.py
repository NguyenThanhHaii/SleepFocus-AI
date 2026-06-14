"""Validate Stage 8 backend API files and runtime behavior."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from fastapi.testclient import TestClient

PROJECT_DIR = Path(__file__).resolve().parents[1]
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

REQUIRED_FILES = [
    PROJECT_DIR / "app" / "backend" / "main.py",
    PROJECT_DIR / "app" / "backend" / "config.py",
    PROJECT_DIR / "app" / "backend" / "schemas.py",
    PROJECT_DIR / "app" / "backend" / "model_service.py",
    PROJECT_DIR / "app" / "backend" / "explanation_service.py",
    PROJECT_DIR / "app" / "backend" / "validation.py",
    PROJECT_DIR / "app" / "backend" / "utils.py",
    PROJECT_DIR / "app" / "backend" / "exceptions.py",
    PROJECT_DIR / "app" / "backend" / "README.md",
    PROJECT_DIR / "models" / "final" / "deployable_model_bundle.joblib",
    PROJECT_DIR / "models" / "final" / "deployable_model_metadata.json",
    PROJECT_DIR / "models" / "final" / "deployable_model_feature_names.json",
    PROJECT_DIR / "docs" / "api_design.md",
    PROJECT_DIR / "docs" / "system_design.md",
]

SAMPLE_PAYLOAD = {
    "age": 28,
    "gender": "Male",
    "occupation": "Software Engineer",
    "bmi": 23.5,
    "sleep_duration_hrs": 7.2,
    "sleep_latency_mins": 18,
    "wake_episodes_per_night": 1,
    "caffeine_mg_before_bed": 60,
    "alcohol_units_before_bed": 0,
    "screen_time_before_bed_mins": 70,
    "exercise_day": 1,
    "steps_that_day": 8500,
    "nap_duration_mins": 20,
    "stress_score": 4,
    "work_hours_that_day": 8,
    "chronotype": "Morning",
    "mental_health_condition": "Healthy",
    "heart_rate_resting_bpm": 62,
    "sleep_aid_used": 0,
    "shift_work": 0,
    "room_temperature_celsius": 24,
    "weekend_sleep_diff_hrs": 0.5,
    "season": "Summer",
    "day_type": "Weekday",
}

MINIMAL_PAYLOAD = {
    "sleep_duration_hrs": 7.2,
    "exercise_day": 1,
    "stress_score": 4,
}


def assert_required_files() -> None:
    missing = [str(path.relative_to(PROJECT_DIR)) for path in REQUIRED_FILES if not path.exists()]
    assert not missing, "Missing Stage 8 files: " + ", ".join(missing)


def assert_deployable_metadata() -> None:
    metadata_path = PROJECT_DIR / "models" / "final" / "deployable_model_metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    assert metadata.get("scenario") == "deployable_feature", "Deployable model must use deployable_feature."
    assert metadata.get("model_role") == "prototype_candidate", "Deployable model role must be prototype_candidate."
    assert metadata.get("default_backend_model") is True, "Deployable model must be marked as default_backend_model."
    assert "sleep_quality_score" not in metadata.get("features", []), "API model must not use sleep_quality_score."


def assert_api_runtime() -> None:
    from app.backend.main import app

    client = TestClient(app)

    health = client.get("/health")
    assert health.status_code == 200, health.text
    health_payload = health.json()
    assert health_payload["model_loaded"] is True, health_payload
    assert health_payload["scenario"] == "deployable_feature", health_payload

    info = client.get("/model-info")
    assert info.status_code == 200, info.text
    info_payload = info.json()
    assert info_payload["scenario"] == "deployable_feature", info_payload
    assert "sleep_quality_score" in info_payload["feature_policy"]["excluded_from_deployment"]
    assert info_payload["uncertainty_policy"]["estimated_error_mae"] > 0

    prediction = client.post("/predict", json=SAMPLE_PAYLOAD)
    assert prediction.status_code == 200, prediction.text
    pred_payload = prediction.json()
    assert 0 <= pred_payload["predicted_cognitive_performance_score"] <= 100
    assert pred_payload["scenario"] == "deployable_feature"
    assert pred_payload["input_quality"] in {"high", "medium", "low"}
    assert "estimated_error_mae" in pred_payload
    assert pred_payload["estimated_error_mae"] > 0
    assert "estimated_score_range" in pred_payload
    assert pred_payload["estimated_score_range"]["lower"] <= pred_payload["predicted_cognitive_performance_score"] <= pred_payload["estimated_score_range"]["upper"]
    assert "uncertainty_note" in pred_payload
    assert "disclaimer" in pred_payload

    minimal_prediction = client.post("/predict", json=MINIMAL_PAYLOAD)
    assert minimal_prediction.status_code == 200, minimal_prediction.text
    minimal_payload = minimal_prediction.json()
    assert minimal_payload["missing_input_count"] > 0
    assert minimal_payload["input_quality"] in {"medium", "low"}

    invalid = client.post("/predict", json={"sleep_duration_hrs": 30, "exercise_day": 1, "stress_score": 4})
    assert invalid.status_code == 422, invalid.text
    assert invalid.json()["error"]["code"] == "VALIDATION_ERROR"


def main() -> None:
    assert_required_files()
    print("[OK] Stage 8 source files and model artifacts exist.")
    assert_deployable_metadata()
    print("[OK] Deployable model metadata is valid.")
    assert_api_runtime()
    print("[OK] Backend API runtime checks passed.")
    print("[SleepFocus-AI] Stage 8 validation passed.")


if __name__ == "__main__":
    main()
