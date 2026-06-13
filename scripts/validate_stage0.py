"""Validate Stage 0 project setup for SleepFocus-AI.

Checks:
- Required folders exist.
- Key configuration files exist.
- Raw dataset exists and contains expected columns.

Run from project root:
    python scripts/validate_stage0.py
"""

from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd
import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = PROJECT_ROOT / "config" / "project_config.yaml"

REQUIRED_DIRS = [
    "config",
    "data/raw",
    "data/processed",
    "notebooks",
    "reports/tables",
    "reports/figures",
    "reports/drafts",
    "reports/final",
    "docs/decision_logs",
    "models/final",
    "models/experiments",
    "app/backend",
    "app/frontend/src",
    "deployment",
    "slides/final_presentation",
    "scripts",
]

EXPECTED_COLUMNS = [
    "person_id",
    "age",
    "gender",
    "occupation",
    "bmi",
    "country",
    "sleep_duration_hrs",
    "sleep_quality_score",
    "rem_percentage",
    "deep_sleep_percentage",
    "sleep_latency_mins",
    "wake_episodes_per_night",
    "caffeine_mg_before_bed",
    "alcohol_units_before_bed",
    "screen_time_before_bed_mins",
    "exercise_day",
    "steps_that_day",
    "nap_duration_mins",
    "stress_score",
    "work_hours_that_day",
    "chronotype",
    "mental_health_condition",
    "heart_rate_resting_bpm",
    "sleep_aid_used",
    "shift_work",
    "room_temperature_celsius",
    "weekend_sleep_diff_hrs",
    "season",
    "day_type",
    "cognitive_performance_score",
    "sleep_disorder_risk",
    "felt_rested",
]


def fail(message: str) -> None:
    """Print a validation error and exit."""
    print(f"[ERROR] {message}")
    sys.exit(1)


def load_config() -> dict:
    """Load project YAML configuration."""
    if not CONFIG_PATH.exists():
        fail(f"Missing config file: {CONFIG_PATH.relative_to(PROJECT_ROOT)}")
    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def validate_dirs() -> None:
    """Validate required folder structure."""
    missing = [path for path in REQUIRED_DIRS if not (PROJECT_ROOT / path).is_dir()]
    if missing:
        fail("Missing directories: " + ", ".join(missing))
    print("[OK] Required directories exist.")


def validate_dataset(config: dict) -> None:
    """Validate raw dataset location and expected schema."""
    dataset_path = PROJECT_ROOT / config["paths"]["raw_data"]
    if not dataset_path.exists():
        fail(f"Dataset not found: {dataset_path.relative_to(PROJECT_ROOT)}")

    df_head = pd.read_csv(dataset_path, nrows=5)
    actual_columns = list(df_head.columns)
    missing_columns = [col for col in EXPECTED_COLUMNS if col not in actual_columns]
    extra_columns = [col for col in actual_columns if col not in EXPECTED_COLUMNS]

    if missing_columns:
        fail("Dataset is missing expected columns: " + ", ".join(missing_columns))
    if extra_columns:
        fail("Dataset has unexpected columns: " + ", ".join(extra_columns))

    row_count = sum(1 for _ in dataset_path.open("r", encoding="utf-8")) - 1
    print(f"[OK] Dataset schema valid. Rows detected: {row_count:,}")


def validate_targets(config: dict) -> None:
    """Validate primary and excluded target configuration."""
    primary_target = config["targets"]["primary_regression_target"]
    excluded_targets = set(config["targets"]["excluded_targets"])
    if primary_target != "cognitive_performance_score":
        fail("Primary target must be cognitive_performance_score.")
    if excluded_targets != {"sleep_disorder_risk", "felt_rested"}:
        fail("Excluded targets must be sleep_disorder_risk and felt_rested.")
    print("[OK] Target configuration valid.")


def main() -> None:
    """Run all validation checks."""
    print("[SleepFocus-AI] Validating Stage 0 setup...")
    config = load_config()
    validate_dirs()
    validate_dataset(config)
    validate_targets(config)
    print("[SleepFocus-AI] Stage 0 validation passed.")


if __name__ == "__main__":
    main()
