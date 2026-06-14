"""Validate Stage 7 XAI outputs for SleepFocus-AI."""

from __future__ import annotations

import csv
from pathlib import Path
import sys


def find_project_root() -> Path:
    current = Path.cwd().resolve()
    markers = ["config/project_config.yaml", "data", "notebooks", "reports"]
    for candidate in [current, *current.parents]:
        if all((candidate / marker).exists() for marker in markers):
            return candidate
    return current


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def require_columns(path: Path, required_columns: set[str]) -> list[dict[str, str]]:
    rows = read_csv_rows(path)
    if not rows:
        raise AssertionError(f"CSV has no rows: {path}")
    missing = required_columns - set(rows[0].keys())
    if missing:
        raise AssertionError(f"Missing columns in {path.name}: {sorted(missing)}")
    return rows


def main() -> int:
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
        "docs/limitations_and_ethics.md",
    ]
    missing = [path for path in expected_files if not (project_dir / path).exists()]
    if missing:
        print("[ERROR] Missing Stage 7 files:")
        for path in missing:
            print(f"  - {path}")
        return 1

    tables_dir = project_dir / "reports" / "tables"
    global_rows = require_columns(tables_dir / "07_global_shap_importance.csv", {"feature_index", "transformed_feature", "display_feature", "input_feature", "mean_abs_shap", "mean_shap", "rank"})
    input_rows = require_columns(tables_dir / "07_input_feature_shap_importance.csv", {"input_feature", "mean_abs_shap", "mean_shap", "n_transformed_features", "rank"})
    local_rows = require_columns(tables_dir / "07_local_explanation_cases.csv", {"case_id", "case_type", "sample_position", "y_true", "y_pred", "absolute_error"})
    contribution_rows = require_columns(tables_dir / "07_local_feature_contributions.csv", {"case_id", "rank", "display_feature", "input_feature", "shap_value", "absolute_shap_value"})
    consistency_rows = require_columns(tables_dir / "07_xai_consistency_checks.csv", {"check_item", "evidence", "interpretation", "risk_level"})

    if len(global_rows) < 5 or len(input_rows) < 5:
        raise AssertionError("SHAP importance tables are unexpectedly small.")
    if {row["case_type"] for row in local_rows} != {"low", "medium", "high"}:
        raise AssertionError("Expected local cases low/medium/high.")
    if len(contribution_rows) < 30:
        raise AssertionError("Local contribution table should contain at least 30 rows.")

    check_items = {row["check_item"] for row in consistency_rows}
    if "Model role" not in check_items:
        raise AssertionError("XAI consistency checks must include a model-role check.")

    limitations_text = (project_dir / "docs" / "limitations_and_ethics.md").read_text(encoding="utf-8").lower()
    for phrase in ["synthetic", "not be used for medical diagnosis", "sleep_quality_score", "sensitive"]:
        if phrase not in limitations_text:
            raise AssertionError(f"limitations_and_ethics.md missing phrase: {phrase}")

    print("[OK] Stage 7 tables, figures, and ethics documents exist.")
    print("[OK] Stage 7 XAI outputs are valid.")
    print("[SleepFocus-AI] Stage 7 validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
