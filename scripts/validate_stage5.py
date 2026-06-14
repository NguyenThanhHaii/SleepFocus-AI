"""Validate Stage 5 rule-leakage outputs for SleepFocus-AI."""

from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd


def find_project_root() -> Path:
    current = Path.cwd().resolve()
    markers = ["config/project_config.yaml", "data", "notebooks", "reports"]
    for candidate in [current, *current.parents]:
        if all((candidate / marker).exists() for marker in markers):
            return candidate
    return current


def main() -> int:
    project_dir = find_project_root()
    print(f"[SleepFocus-AI] Validating Stage 5 outputs in: {project_dir}")
    expected_files = [
        "notebooks/05_rule_leakage_analysis.ipynb",
        "reports/tables/05_ablation_summary.csv",
        "reports/tables/05_leakage_interpretation_summary.csv",
        "reports/tables/05_feature_set_risk_assessment.csv",
        "reports/tables/05_model_role_recommendations.csv",
        "reports/figures/05_delta_mae_by_scenario.png",
        "reports/figures/05_delta_rmse_by_scenario.png",
        "reports/figures/05_delta_r2_by_scenario.png",
        "reports/figures/05_deployability_tradeoff.png",
        "reports/figures/05_feature_set_performance_map.png",
        "reports/drafts/05_rule_leakage_discussion.md",
    ]
    missing = [path for path in expected_files if not (project_dir / path).exists()]
    if missing:
        print("[ERROR] Missing Stage 5 files:")
        for path in missing:
            print(f"  - {path}")
        return 1

    tables_dir = project_dir / "reports" / "tables"
    ablation = pd.read_csv(tables_dir / "05_ablation_summary.csv")
    roles = pd.read_csv(tables_dir / "05_model_role_recommendations.csv")

    errors: list[str] = []
    for scenario in ["full_feature", "no_sleep_quality", "deployable_feature"]:
        if scenario not in set(ablation["scenario"]):
            errors.append(f"05_ablation_summary.csv missing scenario={scenario}")
        if scenario not in set(roles["scenario"]):
            errors.append(f"05_model_role_recommendations.csv missing scenario={scenario}")

    role_by_scenario = dict(zip(roles["scenario"], roles["model_role"]))
    if role_by_scenario.get("full_feature") != "research_benchmark":
        errors.append("full_feature must be labeled research_benchmark.")
    if role_by_scenario.get("no_sleep_quality") != "leakage_reduced_research_model":
        errors.append("no_sleep_quality must be labeled leakage_reduced_research_model.")
    if role_by_scenario.get("deployable_feature") != "prototype_candidate":
        errors.append("deployable_feature must be labeled prototype_candidate.")

    if errors:
        print("[ERROR] Stage 5 validation failed:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print("[OK] Stage 5 leakage and model-role outputs are valid.")
    print("[SleepFocus-AI] Stage 5 validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
