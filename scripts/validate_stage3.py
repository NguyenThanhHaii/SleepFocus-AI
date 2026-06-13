"""Validate Stage 3 outputs for SleepFocus-AI.

Run from the project root:
    python scripts/validate_stage3.py
"""

from __future__ import annotations

from pathlib import Path
import sys

import joblib
import pandas as pd


def find_project_root() -> Path:
    """Find the project root using expected project markers."""
    current = Path.cwd().resolve()
    markers = ["config/project_config.yaml", "config/experiment_config.json", "data/raw", "notebooks"]

    for candidate in [current, *current.parents]:
        if all((candidate / marker).exists() for marker in markers):
            return candidate

    return current


def require_files(project_dir: Path, expected_files: list[str]) -> list[str]:
    """Return expected files that are missing."""
    return [path for path in expected_files if not (project_dir / path).exists()]


def validate_tables(project_dir: Path) -> None:
    """Validate the required Stage 3 summary tables."""
    split_summary = pd.read_csv(project_dir / "reports/tables/03_split_summary.csv")
    scenario_summary = pd.read_csv(project_dir / "reports/tables/03_scenario_preprocessing_summary.csv")
    final_feature_list = pd.read_csv(project_dir / "reports/tables/03_final_feature_list.csv")
    transformed_summary = pd.read_csv(project_dir / "reports/tables/03_transformed_feature_summary.csv")
    quality_checks = pd.read_csv(project_dir / "reports/tables/03_preprocessing_quality_checks.csv")

    required_splits = {"train", "validation", "test"}
    actual_splits = set(split_summary["split"].astype(str))
    missing_splits = required_splits - actual_splits
    if missing_splits:
        raise AssertionError(f"Missing split rows: {sorted(missing_splits)}")

    if scenario_summary.empty:
        raise AssertionError("Scenario preprocessing summary is empty.")

    if final_feature_list.empty:
        raise AssertionError("Final feature list is empty.")

    if transformed_summary.empty:
        raise AssertionError("Transformed feature summary is empty.")

    failed_quality = quality_checks[quality_checks["status"].astype(str) != "passed"]
    if not failed_quality.empty:
        raise AssertionError("Some preprocessing quality checks did not pass.")


def validate_bundle(project_dir: Path) -> None:
    """Validate the processed joblib bundle used by Stage 4."""
    bundle_path = project_dir / "data/processed/03_processed_bundle.joblib"
    bundle = joblib.load(bundle_path)

    required_bundle_keys = {"target", "random_state", "splits", "raw", "scenarios", "forbidden_columns"}
    missing_keys = required_bundle_keys - set(bundle)
    if missing_keys:
        raise AssertionError(f"Bundle missing keys: {sorted(missing_keys)}")

    raw = bundle["raw"]
    scenarios = bundle["scenarios"]
    forbidden_columns = set(bundle["forbidden_columns"])

    required_raw_keys = {"X_train", "X_val", "X_test", "y_train", "y_val", "y_test"}
    missing_raw_keys = required_raw_keys - set(raw)
    if missing_raw_keys:
        raise AssertionError(f"Bundle raw split missing keys: {sorted(missing_raw_keys)}")

    split_indices = bundle["splits"]
    train_index = set(split_indices["train_index"])
    validation_index = set(split_indices["validation_index"])
    test_index = set(split_indices["test_index"])

    if train_index & validation_index:
        raise AssertionError("Train and validation indices overlap.")
    if train_index & test_index:
        raise AssertionError("Train and test indices overlap.")
    if validation_index & test_index:
        raise AssertionError("Validation and test indices overlap.")

    if not scenarios:
        raise AssertionError("No scenarios found in processed bundle.")

    for scenario_name, scenario_data in scenarios.items():
        required_scenario_keys = {
            "features",
            "numeric_features",
            "categorical_features",
            "preprocessor",
            "transformed_feature_names",
            "X_train",
            "X_val",
            "X_test",
        }
        missing_scenario_keys = required_scenario_keys - set(scenario_data)
        if missing_scenario_keys:
            raise AssertionError(f"{scenario_name} missing keys: {sorted(missing_scenario_keys)}")

        features = set(scenario_data["features"])
        forbidden_used = sorted(features & forbidden_columns)
        if forbidden_used:
            raise AssertionError(f"Forbidden columns in {scenario_name}: {forbidden_used}")

        if scenario_data["X_train"].shape[0] != len(raw["y_train"]):
            raise AssertionError(f"Train row mismatch in {scenario_name}.")
        if scenario_data["X_val"].shape[0] != len(raw["y_val"]):
            raise AssertionError(f"Validation row mismatch in {scenario_name}.")
        if scenario_data["X_test"].shape[0] != len(raw["y_test"]):
            raise AssertionError(f"Test row mismatch in {scenario_name}.")

        if scenario_data["X_train"].shape[1] != len(scenario_data["transformed_feature_names"]):
            raise AssertionError(f"Transformed feature-name mismatch in {scenario_name}.")


def main() -> int:
    """Validate Stage 3 notebook artifacts."""
    project_dir = find_project_root()
    print(f"[SleepFocus-AI] Validating Stage 3 outputs in: {project_dir}")

    expected_files = [
        "notebooks/03_data_preparation_pipeline.ipynb",
        "data/processed/03_processed_bundle.joblib",
        "reports/tables/03_split_summary.csv",
        "reports/tables/03_scenario_preprocessing_summary.csv",
        "reports/tables/03_final_feature_list.csv",
        "reports/tables/03_transformed_feature_summary.csv",
        "reports/tables/03_preprocessing_quality_checks.csv",
    ]

    missing_files = require_files(project_dir, expected_files)
    if missing_files:
        print("[ERROR] Missing Stage 3 files:")
        for path in missing_files:
            print(f"  - {path}")
        return 1

    try:
        validate_tables(project_dir)
        print("[OK] Stage 3 tables are valid.")

        validate_bundle(project_dir)
        print("[OK] Processed bundle is valid and leakage-safe.")

    except Exception as exc:  # noqa: BLE001 - display validation error clearly.
        print(f"[ERROR] {exc}")
        return 1

    print("[SleepFocus-AI] Stage 3 validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
