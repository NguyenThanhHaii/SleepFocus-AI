"""Validate Stage 1 outputs for SleepFocus-AI.

Run from the project root:
    python scripts/validate_stage1.py
"""

from __future__ import annotations

from pathlib import Path
import sys


def find_project_root() -> Path:
    """Find the project root using expected project markers."""
    current = Path.cwd().resolve()
    markers = ["config/project_config.yaml", "data/raw", "notebooks"]

    for candidate in [current, *current.parents]:
        if all((candidate / marker).exists() for marker in markers):
            return candidate

    return current


def main() -> int:
    """Validate required Stage 1 notebook artifacts."""
    project_dir = find_project_root()
    print(f"[SleepFocus-AI] Validating Stage 1 outputs in: {project_dir}")

    expected_files = [
        # Notebook
        "notebooks/01_data_audit_eda.ipynb",

        # Core tables
        "reports/tables/01_data_audit_summary.csv",
        "reports/tables/01_column_quality.csv",
        "reports/tables/01_numeric_summary.csv",
        "reports/tables/01_categorical_summary.csv",
        "reports/tables/01_data_dictionary.csv",
        "reports/tables/01_target_audit.csv",
        "reports/tables/01_feature_target_correlation.csv",
        "reports/tables/01_top_correlation_matrix.csv",
        "reports/tables/01_categorical_target_summary.csv",
        "reports/tables/01_numeric_outlier_summary.csv",
        "reports/tables/01_leakage_risk_notes.csv",
        "reports/tables/01_key_findings.csv",

        # Core figures
        "reports/figures/01_target_distribution.png",
        "reports/figures/01_target_boxplot.png",
        "reports/figures/01_top_numeric_correlations.png",
        "reports/figures/01_correlation_heatmap.png",

        # Scatter figures
        "reports/figures/01_scatter_sleep_quality_score_vs_target.png",
        "reports/figures/01_scatter_stress_score_vs_target.png",
        "reports/figures/01_scatter_sleep_duration_hrs_vs_target.png",
        "reports/figures/01_scatter_rem_percentage_vs_target.png",
        "reports/figures/01_scatter_deep_sleep_percentage_vs_target.png",
        "reports/figures/01_scatter_sleep_latency_mins_vs_target.png",

        # Categorical target figures
        "reports/figures/01_target_by_occupation.png",
        "reports/figures/01_target_by_gender.png",
        "reports/figures/01_target_by_chronotype.png",
        "reports/figures/01_target_by_shift_work.png",
        "reports/figures/01_target_by_mental_health_condition.png",
        "reports/figures/01_target_by_day_type.png",
        "reports/figures/01_target_by_season.png",

        # Draft handoff
        "reports/drafts/01_data_story.md",
    ]

    missing_files = [path for path in expected_files if not (project_dir / path).exists()]

    if missing_files:
        print("[ERROR] Missing Stage 1 files:")
        for path in missing_files:
            print(f"  - {path}")
        return 1

    print("[OK] Stage 1 notebook and outputs exist.")
    print("[SleepFocus-AI] Stage 1 validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())