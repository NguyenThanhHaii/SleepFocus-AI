"""Validate Stage 6 outputs for SleepFocus-AI.

Run from the project root:
    python scripts/validate_stage6.py
"""

from __future__ import annotations

import csv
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


def read_header(path: Path) -> list[str]:
    """Read a CSV header without loading the full file."""
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        return next(reader, [])


def count_rows(path: Path) -> int:
    """Count data rows in a CSV file."""
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        next(reader, None)
        return sum(1 for _ in reader)


def require_columns(path: Path, required_columns: set[str]) -> list[str]:
    """Return missing columns for a CSV file."""
    header = set(read_header(path))
    return sorted(required_columns - header)


def main() -> int:
    """Validate required Stage 6 artifacts."""
    project_dir = find_project_root()
    print(f"[SleepFocus-AI] Validating Stage 6 outputs in: {project_dir}")

    expected_files = [
        "notebooks/06_error_analysis.ipynb",
        "reports/tables/06_prediction_error_records.csv",
        "reports/tables/06_error_summary.csv",
        "reports/tables/06_error_by_target_group.csv",
        "reports/tables/06_error_by_subgroup.csv",
        "reports/tables/06_top_worst_predictions.csv",
        "reports/figures/06_residual_distribution.png",
        "reports/figures/06_absolute_error_distribution.png",
        "reports/figures/06_residual_vs_prediction.png",
        "reports/figures/06_actual_vs_predicted_error_colored.png",
        "reports/figures/06_error_by_target_group.png",
        "reports/figures/06_top_subgroup_errors.png",
        "reports/drafts/06_error_analysis_summary.md",
    ]

    missing_files = [path for path in expected_files if not (project_dir / path).exists()]
    if missing_files:
        print("[ERROR] Missing Stage 6 files:")
        for path in missing_files:
            print(f"  - {path}")
        return 1

    required_columns = {
        "reports/tables/06_prediction_error_records.csv": {
            "y_true", "y_pred", "error", "absolute_error", "squared_error", "prediction_direction"
        },
        "reports/tables/06_error_summary.csv": {
            "target", "scenario", "model_name", "mae", "rmse", "r2", "median_absolute_error", "mean_error"
        },
        "reports/tables/06_error_by_target_group.csv": {
            "group_type", "group", "n_samples", "mae", "rmse", "mean_error"
        },
        "reports/tables/06_error_by_subgroup.csv": {
            "group_type", "group", "n_samples", "mae", "rmse", "mean_error"
        },
        "reports/tables/06_top_worst_predictions.csv": {
            "y_true", "y_pred", "error", "absolute_error", "prediction_direction"
        },
    }

    for relative_path, columns in required_columns.items():
        path = project_dir / relative_path
        missing_columns = require_columns(path, columns)
        if missing_columns:
            print(f"[ERROR] Missing columns in {relative_path}: {missing_columns}")
            return 1
        if count_rows(path) == 0:
            print(f"[ERROR] Empty CSV output: {relative_path}")
            return 1

    for relative_path in expected_files:
        path = project_dir / relative_path
        if path.suffix.lower() in {".png", ".md", ".ipynb"} and path.stat().st_size == 0:
            print(f"[ERROR] Empty output file: {relative_path}")
            return 1

    print("[OK] Stage 6 tables and figures exist.")
    print("[OK] Stage 6 error-analysis outputs are valid.")
    print("[SleepFocus-AI] Stage 6 validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
