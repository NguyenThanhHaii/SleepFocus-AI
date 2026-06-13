"""Stage 0 helper for SleepFocus-AI.

This script verifies that the expected project folders and key files exist.
It does not create a Conda environment; use setup_project.ps1 for the full Windows/Anaconda flow.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_validation() -> None:
    """Run the Stage 0 validation script."""
    script = PROJECT_ROOT / "scripts" / "validate_stage0.py"
    subprocess.run([sys.executable, str(script)], check=True)


if __name__ == "__main__":
    run_validation()
