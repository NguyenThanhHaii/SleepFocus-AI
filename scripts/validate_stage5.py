"""Validate Stage 5 outputs for SleepFocus-AI.

Run from the project root:
    python scripts/validate_stage5.py
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path


def find_project_root() -> Path:
    """Find the project root using expected project markers."""
    current = Path.cwd().resolve()
    markers = ["config", "notebooks", "reports"]

    for candidate in [current, *current.parents]:
        if all((candidate / marker).exists() for marker in markers):
            return candidate

    return current


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    """Read a CSV file with standard library only."""
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def require_files(project_dir: Path, relative_paths: list[str]) -> list[str]:
    """Return missing relative paths."""
    return [path for path in relative_paths if not (project_dir / path).exists()]


def main() -> int:
    """Validate required Stage 5 artifacts."""
    project_dir = find_project_root()
    print(f"[SleepFocus-AI] Validating Stage 5 outputs in: {project_dir}")

    expected_files = [
        "notebooks/05_rule_leakage_analysis.ipynb",
        "reports/tables/05_ablation_summary.csv",
        "reports/tables/05_leakage_interpretation_summary.csv",
        "reports/tables/05_feature_set_risk_assessment.csv",
        "reports/figures/05_delta_mae_by_scenario.png",
        "reports/figures/05_delta_rmse_by_scenario.png",
        "reports/figures/05_delta_r2_by_scenario.png",
        "reports/figures/05_deployability_tradeoff.png",
        "reports/figures/05_feature_set_performance_map.png",
        "reports/drafts/05_rule_leakage_discussion.md",
    ]

    missing_files = require_files(project_dir, expected_files)
    if missing_files:
        print("[ERROR] Missing Stage 5 files:")
        for path in missing_files:
            print(f"  - {path}")
        return 1

    ablation_path = project_dir / "reports/tables/05_ablation_summary.csv"
    rows = read_csv_rows(ablation_path)

    if not rows:
        print("[ERROR] 05_ablation_summary.csv is empty.")
        return 1

    required_columns = {
        "scenario",
        "val_mae",
        "val_rmse",
        "val_r2",
        "delta_mae_vs_full",
        "delta_rmse_vs_full",
        "delta_r2_vs_full",
        "relative_mae_increase_pct",
        "contains_sleep_quality_score",
        "leakage_concern_level",
        "interpretation",
    }
    available_columns = set(rows[0].keys())
    missing_columns = sorted(required_columns - available_columns)

    if missing_columns:
        print("[ERROR] Missing columns in 05_ablation_summary.csv:")
        for column in missing_columns:
            print(f"  - {column}")
        return 1

    required_scenarios = {
        "full_feature",
        "no_sleep_quality",
        "deployable_feature",
        "sleep_architecture_only",
        "lifestyle_only",
        "psychological_only",
        "no_psychological_features",
    }
    scenarios = {row["scenario"] for row in rows}
    missing_scenarios = sorted(required_scenarios - scenarios)

    if missing_scenarios:
        print("[ERROR] Missing scenarios in 05_ablation_summary.csv:")
        for scenario in missing_scenarios:
            print(f"  - {scenario}")
        return 1

    full_rows = [row for row in rows if row["scenario"] == "full_feature"]
    if len(full_rows) != 1:
        print("[ERROR] Expected exactly one full_feature row.")
        return 1

    try:
        full_delta_mae = float(full_rows[0]["delta_mae_vs_full"])
        full_delta_r2 = float(full_rows[0]["delta_r2_vs_full"])
    except ValueError:
        print("[ERROR] Delta metrics are not numeric for full_feature.")
        return 1

    if abs(full_delta_mae) > 1e-9 or abs(full_delta_r2) > 1e-9:
        print("[ERROR] full_feature delta metrics should be zero.")
        return 1

    concern_levels = {row["leakage_concern_level"] for row in rows}
    valid_levels = {"low", "medium", "high"}
    invalid_levels = sorted(concern_levels - valid_levels)

    if invalid_levels:
        print("[ERROR] Invalid leakage concern labels:")
        for level in invalid_levels:
            print(f"  - {level}")
        return 1

    print("[OK] Stage 5 tables and figures exist.")
    print("[OK] Ablation summary is valid.")
    print("[SleepFocus-AI] Stage 5 validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
