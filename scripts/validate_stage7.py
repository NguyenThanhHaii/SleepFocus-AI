"""Validate Stage 7 XAI outputs for SleepFocus-AI.

Run from the project root:
    python scripts/validate_stage7.py
"""

from __future__ import annotations

import csv
from pathlib import Path
import sys


def find_project_root() -> Path:
    """Find the project root using expected project markers."""
    current = Path.cwd().resolve()
    markers = ["config/project_config.yaml", "data", "notebooks", "reports"]
    for candidate in [current, *current.parents]:
        if all((candidate / marker).exists() for marker in markers):
            return candidate
    return current


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    """Read CSV rows as dictionaries."""
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def require_columns(path: Path, required_columns: set[str]) -> list[dict[str, str]]:
    """Validate required CSV columns."""
    rows = read_csv_rows(path)
    if not rows:
        raise AssertionError(f"CSV has no rows: {path}")
    missing = required_columns - set(rows[0].keys())
    if missing:
        raise AssertionError(f"Missing columns in {path.name}: {sorted(missing)}")
    return rows


def main() -> int:
    """Validate Stage 7 output files and table structure."""
    project_dir = find_project_root()
    print(f"[SleepFocus-AI] Validating Stage 7 outputs in: {project_dir}")

    expected_files = [
        "notebooks/07_xai.ipynb",
        "reports/tables/07_global_shap_importance.csv",
        "reports/tables/07_input_feature_shap_importance.csv",
        "reports/tables/07_local_explanation_cases.csv",
        "reports/tables/07_local_feature_contributions.csv",
        "reports/tables/07_xai_consistency_checks.csv",
        "reports/figures/07_shap_bar_importance.png",
        "reports/figures/07_shap_summary_beeswarm.png",
        "reports/figures/07_shap_dependence_top_1.png",
        "reports/figures/07_shap_dependence_top_2.png",
        "reports/figures/07_shap_dependence_top_3.png",
        "reports/figures/07_shap_waterfall_low.png",
        "reports/figures/07_shap_waterfall_medium.png",
        "reports/figures/07_shap_waterfall_high.png",
        "reports/drafts/07_xai_summary.md",
        "docs/model_card.md",
    ]

    missing = [path for path in expected_files if not (project_dir / path).exists()]
    if missing:
        print("[ERROR] Missing Stage 7 files:")
        for path in missing:
            print(f"  - {path}")
        return 1

    tables_dir = project_dir / "reports" / "tables"

    global_rows = require_columns(
        tables_dir / "07_global_shap_importance.csv",
        {"feature_index", "transformed_feature", "display_feature", "input_feature", "mean_abs_shap", "mean_shap", "rank"},
    )
    input_rows = require_columns(
        tables_dir / "07_input_feature_shap_importance.csv",
        {"input_feature", "mean_abs_shap", "mean_shap", "n_transformed_features", "rank"},
    )
    local_rows = require_columns(
        tables_dir / "07_local_explanation_cases.csv",
        {"case_id", "case_type", "sample_position", "y_true", "y_pred", "absolute_error"},
    )
    contribution_rows = require_columns(
        tables_dir / "07_local_feature_contributions.csv",
        {"case_id", "rank", "display_feature", "input_feature", "shap_value", "absolute_shap_value"},
    )
    consistency_rows = require_columns(
        tables_dir / "07_xai_consistency_checks.csv",
        {"check_item", "evidence", "interpretation", "risk_level"},
    )

    if len(global_rows) < 5 or len(input_rows) < 5:
        raise AssertionError("SHAP importance tables are unexpectedly small.")

    feature_indices = [int(float(row["feature_index"])) for row in global_rows]
    if len(feature_indices) != len(set(feature_indices)):
        raise AssertionError("Global SHAP table contains duplicate feature_index values.")

    top_rows = sorted(global_rows, key=lambda row: int(float(row["rank"])))[:3]
    for row in top_rows:
        feature_index = int(float(row["feature_index"]))
        if feature_index < 0:
            raise AssertionError(f"Invalid feature_index in top SHAP rows: {feature_index}")
        if float(row["mean_abs_shap"]) <= 0:
            raise AssertionError("Top SHAP dependence features must have positive mean_abs_shap.")

    local_case_types = {row["case_type"] for row in local_rows}
    if local_case_types != {"low", "medium", "high"}:
        raise AssertionError(f"Expected local cases low/medium/high, got: {sorted(local_case_types)}")

    if len(contribution_rows) < 30:
        raise AssertionError("Local contribution table should contain at least 30 rows.")

    if len(consistency_rows) < 3:
        raise AssertionError("XAI consistency checks should contain at least 3 rows.")

    max_importance = max(float(row["mean_abs_shap"]) for row in input_rows)
    if max_importance <= 0:
        raise AssertionError("Input SHAP importance values must be positive.")

    print("[OK] Stage 7 tables and figures exist.")
    print("[OK] Stage 7 XAI outputs are valid.")
    print("[SleepFocus-AI] Stage 7 validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())