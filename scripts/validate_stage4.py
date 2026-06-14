"""Validate Stage 4 deployment-ready outputs for SleepFocus-AI."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import joblib
import pandas as pd


def find_project_root() -> Path:
    current = Path.cwd().resolve()
    markers = ["config/project_config.yaml", "data", "notebooks"]
    for candidate in [current, *current.parents]:
        if all((candidate / marker).exists() for marker in markers):
            return candidate
    return current


def require_columns(df: pd.DataFrame, columns: list[str], table_name: str) -> list[str]:
    return [f"{table_name}: missing column '{column}'" for column in columns if column not in df.columns]


def validate_bundle(path: Path, metadata_path: Path, expected_role: str, expected_scenario: str | None = None) -> list[str]:
    errors: list[str] = []
    bundle = joblib.load(path)
    if not isinstance(bundle, dict):
        return [f"{path.name} must contain a dictionary."]
    for key in ["metadata", "model", "preprocessor"]:
        if key not in bundle:
            errors.append(f"{path.name} is missing key: {key}")

    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    for key in ["target", "scenario", "model_name", "features", "test_metrics", "validation_metrics", "model_role"]:
        if key not in metadata:
            errors.append(f"{metadata_path.name} is missing key: {key}")

    if metadata.get("model_role") != expected_role:
        errors.append(f"{metadata_path.name} expected model_role={expected_role}, got {metadata.get('model_role')}")
    if expected_scenario is not None and metadata.get("scenario") != expected_scenario:
        errors.append(f"{metadata_path.name} expected scenario={expected_scenario}, got {metadata.get('scenario')}")
    return errors


def main() -> int:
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
        "reports/tables/04_deployable_test_results.csv",
        "reports/tables/04_model_role_recommendations.csv",
        "reports/figures/04_model_comparison_mae.png",
        "reports/figures/04_model_comparison_rmse.png",
        "reports/figures/04_model_comparison_r2.png",
        "reports/figures/04_actual_vs_predicted.png",
        "reports/figures/04_residual_plot.png",
        "reports/drafts/04_modeling_benchmark_summary.md",
        "models/final/best_model_bundle.joblib",
        "models/final/best_model_metadata.json",
        "models/final/best_model_feature_names.json",
        "models/final/deployable_model_bundle.joblib",
        "models/final/deployable_model_metadata.json",
        "models/final/deployable_model_feature_names.json",
    ]

    missing = [path for path in expected_files if not (project_dir / path).exists()]
    if missing:
        print("[ERROR] Missing Stage 4 files:")
        for path in missing:
            print(f"  - {path}")
        return 1

    tables_dir = project_dir / "reports" / "tables"
    models_dir = project_dir / "models" / "final"

    benchmark = pd.read_csv(tables_dir / "04_model_benchmark_results.csv")
    best_by_scenario = pd.read_csv(tables_dir / "04_best_by_scenario.csv")
    final_test = pd.read_csv(tables_dir / "04_final_test_results.csv")
    deployable_test = pd.read_csv(tables_dir / "04_deployable_test_results.csv")
    model_roles = pd.read_csv(tables_dir / "04_model_role_recommendations.csv")

    errors: list[str] = []
    errors.extend(require_columns(benchmark, ["scenario", "model_name", "config_id", "val_mae", "val_rmse", "val_r2", "is_best_for_scenario"], "04_model_benchmark_results.csv"))
    errors.extend(require_columns(final_test, ["model_role", "scenario", "model_name", "test_mae", "test_rmse", "test_r2", "val_mae"], "04_final_test_results.csv"))
    errors.extend(require_columns(deployable_test, ["model_role", "scenario", "model_name", "test_mae", "test_rmse", "test_r2", "val_mae", "contains_sleep_quality_score"], "04_deployable_test_results.csv"))
    errors.extend(require_columns(model_roles, ["scenario", "model_role", "recommended_use", "deployment_priority", "reason"], "04_model_role_recommendations.csv"))

    if benchmark.empty or best_by_scenario.empty:
        errors.append("Stage 4 benchmark tables must not be empty.")
    if len(final_test) != 1:
        errors.append("04_final_test_results.csv must contain exactly one research benchmark row.")
    if len(deployable_test) != 1:
        errors.append("04_deployable_test_results.csv must contain exactly one deployable row.")

    if not deployable_test.empty:
        row = deployable_test.iloc[0]
        if row.get("scenario") != "deployable_feature":
            errors.append("Deployable test row must use scenario=deployable_feature.")
        if bool(row.get("contains_sleep_quality_score")):
            errors.append("Deployable model must not use sleep_quality_score.")

    required_roles = {"research_benchmark", "leakage_reduced_research_model", "prototype_candidate"}
    if not required_roles.issubset(set(model_roles.get("model_role", pd.Series(dtype=str)))):
        errors.append("04_model_role_recommendations.csv is missing required model roles.")

    errors.extend(validate_bundle(models_dir / "best_model_bundle.joblib", models_dir / "best_model_metadata.json", "research_benchmark"))
    errors.extend(validate_bundle(models_dir / "deployable_model_bundle.joblib", models_dir / "deployable_model_metadata.json", "prototype_candidate", "deployable_feature"))

    deployable_metadata = json.loads((models_dir / "deployable_model_metadata.json").read_text(encoding="utf-8"))
    if deployable_metadata.get("default_backend_model") is not True:
        errors.append("deployable_model_metadata.json must set default_backend_model=true.")
    if deployable_metadata.get("contains_sleep_quality_score") is not False:
        errors.append("deployable_model_metadata.json must set contains_sleep_quality_score=false.")

    if errors:
        print("[ERROR] Stage 4 validation failed:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print("[OK] Stage 4 benchmark and deployable model artifacts are valid.")
    print("[SleepFocus-AI] Stage 4 validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
