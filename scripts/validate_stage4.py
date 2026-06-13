"""Validate Stage 4 outputs for SleepFocus-AI.

Run from the project root with the Conda environment:
    conda run -n sleepfocus-ai python scripts/validate_stage4.py

Or from an activated environment:
    python scripts/validate_stage4.py
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

import joblib
import pandas as pd


def find_project_root() -> Path:
    """Find the project root using expected project markers."""
    current = Path.cwd().resolve()
    markers = ["config/project_config.yaml", "data", "notebooks"]

    for candidate in [current, *current.parents]:
        if all((candidate / marker).exists() for marker in markers):
            return candidate

    return current


def require_files(project_dir: Path, relative_paths: list[str]) -> list[str]:
    """Return missing files from a list of project-relative paths."""
    return [path for path in relative_paths if not (project_dir / path).exists()]


def require_columns(df: pd.DataFrame, columns: list[str], table_name: str) -> list[str]:
    """Return missing columns from a dataframe."""
    missing = [column for column in columns if column not in df.columns]
    return [f"{table_name}: missing column '{column}'" for column in missing]


def main() -> int:
    """Validate required Stage 4 notebook artifacts."""
    project_dir = find_project_root()
    print(f"[SleepFocus-AI] Validating Stage 4 outputs in: {project_dir}")

    expected_files = [
        "notebooks/04_modeling_benchmark.ipynb",
        "reports/tables/04_model_rationale.csv",
        "reports/tables/04_model_benchmark_results.csv",
        "reports/tables/04_best_by_model_family.csv",
        "reports/tables/04_best_by_scenario.csv",
        "reports/tables/04_overall_best_model.csv",
        "reports/tables/04_final_test_results.csv",
        "reports/figures/04_model_comparison_mae.png",
        "reports/figures/04_model_comparison_rmse.png",
        "reports/figures/04_model_comparison_r2.png",
        "reports/figures/04_actual_vs_predicted.png",
        "reports/figures/04_residual_plot.png",
        "reports/drafts/04_modeling_benchmark_summary.md",
        "models/final/best_model_bundle.joblib",
        "models/final/best_model_metadata.json",
        "models/final/best_model_feature_names.json",
    ]

    missing_files = require_files(project_dir, expected_files)
    if missing_files:
        print("[ERROR] Missing Stage 4 files:")
        for path in missing_files:
            print(f"  - {path}")
        return 1

    tables_dir = project_dir / "reports" / "tables"
    models_dir = project_dir / "models" / "final"

    benchmark = pd.read_csv(tables_dir / "04_model_benchmark_results.csv")
    best_by_scenario = pd.read_csv(tables_dir / "04_best_by_scenario.csv")
    overall_best = pd.read_csv(tables_dir / "04_overall_best_model.csv")
    final_test = pd.read_csv(tables_dir / "04_final_test_results.csv")
    rationale = pd.read_csv(tables_dir / "04_model_rationale.csv")

    errors: list[str] = []

    errors.extend(
        require_columns(
            benchmark,
            [
                "scenario",
                "model_family",
                "model_name",
                "config_id",
                "loss_function",
                "hyperparameters",
                "train_mae",
                "train_rmse",
                "train_r2",
                "val_mae",
                "val_rmse",
                "val_r2",
                "n_input_features",
                "n_transformed_features",
                "contains_sleep_quality_score",
                "is_best_for_scenario",
            ],
            "04_model_benchmark_results.csv",
        )
    )
    errors.extend(
        require_columns(
            final_test,
            ["scenario", "model_name", "test_mae", "test_rmse", "test_r2", "val_mae", "val_rmse", "val_r2"],
            "04_final_test_results.csv",
        )
    )
    errors.extend(
        require_columns(
            rationale,
            ["model_family", "model_name", "loss_function", "reason_selected"],
            "04_model_rationale.csv",
        )
    )

    if benchmark.empty:
        errors.append("04_model_benchmark_results.csv is empty.")
    if best_by_scenario.empty:
        errors.append("04_best_by_scenario.csv is empty.")
    if len(overall_best) != 1:
        errors.append("04_overall_best_model.csv must contain exactly one row.")
    if len(final_test) != 1:
        errors.append("04_final_test_results.csv must contain exactly one row.")

    expected_model_names = {"dummy_regressor", "ridge", "random_forest", "hist_gradient_boosting"}
    actual_model_names = set(benchmark.get("model_name", pd.Series(dtype=str)).dropna().unique())
    missing_models = expected_model_names - actual_model_names
    if missing_models:
        errors.append(f"Benchmark is missing model families: {sorted(missing_models)}")

    if "val_mae" in benchmark.columns and benchmark["val_mae"].isna().any():
        errors.append("Validation MAE contains missing values.")
    if "test_mae" in final_test.columns and final_test["test_mae"].isna().any():
        errors.append("Final test MAE contains missing values.")

    model_bundle = joblib.load(models_dir / "best_model_bundle.joblib")
    if not isinstance(model_bundle, dict):
        errors.append("best_model_bundle.joblib must contain a dictionary.")
    else:
        for key in ["metadata", "model", "preprocessor"]:
            if key not in model_bundle:
                errors.append(f"best_model_bundle.joblib is missing key: {key}")

    metadata = json.loads((models_dir / "best_model_metadata.json").read_text(encoding="utf-8"))
    for key in ["target", "scenario", "model_name", "features", "test_metrics", "validation_metrics"]:
        if key not in metadata:
            errors.append(f"best_model_metadata.json is missing key: {key}")

    if errors:
        print("[ERROR] Stage 4 validation failed:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print("[OK] Stage 4 benchmark tables are valid.")
    print("[OK] Final model artifact is valid.")
    print("[SleepFocus-AI] Stage 4 validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
