from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DIR = PROJECT_ROOT / "app" / "frontend"
SRC_DIR = FRONTEND_DIR / "src"

REQUIRED_FILES = [
    FRONTEND_DIR / "package.json",
    FRONTEND_DIR / "index.html",
    FRONTEND_DIR / "vite.config.ts",
    FRONTEND_DIR / "tsconfig.json",
    FRONTEND_DIR / ".env.example",
    FRONTEND_DIR / "README.md",
    SRC_DIR / "main.tsx",
    SRC_DIR / "App.tsx",
    SRC_DIR / "api" / "sleepFocusApi.ts",
    SRC_DIR / "types" / "api.ts",
    SRC_DIR / "components" / "Header.tsx",
    SRC_DIR / "components" / "Sidebar.tsx",
    SRC_DIR / "components" / "ModelStatusCard.tsx",
    SRC_DIR / "components" / "PredictionForm.tsx",
    SRC_DIR / "components" / "PredictionResult.tsx",
    SRC_DIR / "components" / "ExplanationPanel.tsx",
    SRC_DIR / "components" / "InputGuidePanel.tsx",
    SRC_DIR / "components" / "ResultGuidePanel.tsx",
    SRC_DIR / "components" / "ProjectInfoPanels.tsx",
    SRC_DIR / "components" / "DisclaimerBox.tsx",
    SRC_DIR / "components" / "ErrorAlert.tsx",
    SRC_DIR / "utils" / "formatters.ts",
    SRC_DIR / "utils" / "validation.ts",
    SRC_DIR / "styles" / "global.css",
    PROJECT_ROOT / "docs" / "frontend_design.md",
]

FORBIDDEN_FRONTEND_TEXT = [
    "sleep_quality_score",
    "rem_percentage",
    "deep_sleep_percentage",
    "REM Proportion",
    "Slow Wave Sleep",
    "Sleep Efficiency",
    "95% CI",
    "full_feature",
    "Clinical Academic Research System",
]

EXPECTED_FRONTEND_TEXT = [
    "VITE_API_BASE_URL",
    "deployable_feature",
    "prototype_candidate",
    "sleep_duration_hrs",
    "exercise_day",
    "stress_score",
    "estimated_score_range",
    "estimated_error_mae",
    "/predict",
    "/explain",
    "InputGuidePanel",
    "ResultGuidePanel",
    "clearAll",
    "onNavigate",
]


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def assert_required_files() -> None:
    missing = [str(path.relative_to(PROJECT_ROOT)) for path in REQUIRED_FILES if not path.exists()]
    assert not missing, "Missing Stage 9 files: " + ", ".join(missing)
    print("[OK] Stage 9 required frontend files exist.")


def assert_frontend_contract() -> None:
    combined = "\n".join(read_text(path) for path in SRC_DIR.rglob("*") if path.is_file())
    combined += "\n" + read_text(FRONTEND_DIR / ".env.example")
    combined += "\n" + read_text(FRONTEND_DIR / "README.md")

    missing_expected = [item for item in EXPECTED_FRONTEND_TEXT if item not in combined]
    assert not missing_expected, "Expected frontend contract text missing: " + ", ".join(missing_expected)

    forbidden_found = [item for item in FORBIDDEN_FRONTEND_TEXT if item in combined]
    assert not forbidden_found, "Forbidden research-only or misleading text found: " + ", ".join(forbidden_found)

    assert "sleep_duration_hrs: '7.2'" not in combined, "Form should not prefill sample values on first load."
    assert "stress_score: '4'" not in combined, "Form should not prefill sample values on first load."
    print("[OK] Frontend contract uses deployable API and refined UX behavior.")


def assert_package_config() -> None:
    package_text = read_text(FRONTEND_DIR / "package.json")
    for dependency in ["react", "react-dom", "vite", "typescript"]:
        assert dependency in package_text, f"Missing dependency or script reference: {dependency}"

    env_text = read_text(FRONTEND_DIR / ".env.example")
    assert "http://127.0.0.1:8000" in env_text, "Frontend API base URL example is missing."
    print("[OK] Frontend package and environment config are valid.")


def main() -> None:
    assert_required_files()
    assert_package_config()
    assert_frontend_contract()
    print("[SleepFocus-AI] Stage 9 validation passed.")


if __name__ == "__main__":
    main()
