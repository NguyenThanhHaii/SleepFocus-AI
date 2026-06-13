"""Validate Stage 2 outputs for SleepFocus-AI.

Run from the project root:
    python scripts/validate_stage2.py
"""

from __future__ import annotations

from pathlib import Path
import json
import sys

import pandas as pd


REQUIRED_SCENARIOS = {
    "full_feature",
    "no_sleep_quality",
    "deployable_feature",
    "sleep_architecture_only",
    "lifestyle_only",
    "psychological_only",
    "no_psychological_features",
}

FORBIDDEN_COLUMNS = {
    "person_id",
    "cognitive_performance_score",
    "sleep_disorder_risk",
    "felt_rested",
}


def find_project_root() -> Path:
    """Find the project root using expected project markers."""
    current = Path.cwd().resolve()
    markers = ["config/project_config.yaml", "data/raw", "notebooks"]

    for candidate in [current, *current.parents]:
        if all((candidate / marker).exists() for marker in markers):
            return candidate

    return current


def fail(message: str) -> int:
    """Print a validation error and return failure code."""
    print(f"[ERROR] {message}")
    return 1


def main() -> int:
    """Validate required Stage 2 artifacts and feature-set integrity."""
    project_dir = find_project_root()
    print(f"[SleepFocus-AI] Validating Stage 2 outputs in: {project_dir}")

    expected_files = [
        "notebooks/02_feature_role_mapping_experiment_design.ipynb",
        "reports/tables/02_feature_group_summary.csv",
        "reports/tables/02_feature_role_map.csv",
        "reports/tables/02_model_exclusion_rules.csv",
        "reports/tables/02_leakage_risk_features.csv",
        "reports/tables/02_deployable_features.csv",
        "reports/tables/02_experiment_design_matrix.csv",
        "reports/tables/02_experiment_feature_map.csv",
        "config/experiment_config.json",
        "reports/drafts/02_experiment_design_summary.md",
    ]

    missing_files = [path for path in expected_files if not (project_dir / path).exists()]
    if missing_files:
        print("[ERROR] Missing Stage 2 files:")
        for path in missing_files:
            print(f"  - {path}")
        return 1

    raw_data_path = project_dir / "data/raw/sleep_health_dataset.csv"
    if not raw_data_path.exists():
        return fail("Raw dataset is missing: data/raw/sleep_health_dataset.csv")

    df = pd.read_csv(raw_data_path, nrows=5)
    dataset_columns = set(df.columns)

    role_map = pd.read_csv(project_dir / "reports/tables/02_feature_role_map.csv")
    experiment_matrix = pd.read_csv(project_dir / "reports/tables/02_experiment_design_matrix.csv")

    with (project_dir / "config/experiment_config.json").open("r", encoding="utf-8") as file:
        experiment_config = json.load(file)

    if role_map["column_name"].duplicated().any():
        return fail("Feature role map contains duplicate column_name values.")

    if set(role_map["column_name"]) != dataset_columns:
        missing = sorted(dataset_columns - set(role_map["column_name"]))
        extra = sorted(set(role_map["column_name"]) - dataset_columns)
        return fail(f"Feature role map mismatch. Missing={missing}; extra={extra}")

    config_scenarios = experiment_config.get("scenarios", {})
    matrix_scenarios = set(experiment_matrix["scenario_name"])

    if set(config_scenarios) != REQUIRED_SCENARIOS:
        return fail(
            "experiment_config.json scenario names do not match the required Stage 2 design."
        )

    if matrix_scenarios != REQUIRED_SCENARIOS:
        return fail(
            "02_experiment_design_matrix.csv scenario names do not match the required Stage 2 design."
        )

    for scenario_name, features in config_scenarios.items():
        feature_set = set(features)
        invalid_features = sorted(feature_set - dataset_columns)
        forbidden_features = sorted(feature_set & FORBIDDEN_COLUMNS)

        if not features:
            return fail(f"Scenario {scenario_name} has no features.")
        if invalid_features:
            return fail(f"Scenario {scenario_name} has invalid features: {invalid_features}")
        if forbidden_features:
            return fail(
                f"Scenario {scenario_name} contains forbidden columns: {forbidden_features}"
            )

    if "sleep_quality_score" not in config_scenarios["full_feature"]:
        return fail("full_feature must include sleep_quality_score as the ablation reference.")

    if "sleep_quality_score" in config_scenarios["no_sleep_quality"]:
        return fail("no_sleep_quality must exclude sleep_quality_score.")

    if "sleep_quality_score" in config_scenarios["deployable_feature"]:
        return fail("deployable_feature must exclude sleep_quality_score.")

    if "rem_percentage" in config_scenarios["deployable_feature"]:
        return fail("deployable_feature should avoid rem_percentage in the manual app input set.")

    if "deep_sleep_percentage" in config_scenarios["deployable_feature"]:
        return fail(
            "deployable_feature should avoid deep_sleep_percentage in the manual app input set."
        )

    print("[OK] Stage 2 notebook and outputs exist.")
    print("[OK] Feature role map covers all dataset columns.")
    print("[OK] Experiment scenarios are valid and leakage-safe.")
    print("[SleepFocus-AI] Stage 2 validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
