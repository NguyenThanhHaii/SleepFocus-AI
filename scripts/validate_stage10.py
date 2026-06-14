from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = [
    "docker-compose.yml",
    ".dockerignore",
    "app/backend/Dockerfile",
    "app/frontend/Dockerfile",
    "app/frontend/nginx.conf",
    "app/frontend/.env.example",
    "models/final/deployable_model_bundle.joblib",
    "models/final/deployable_model_metadata.json",
    "models/final/deployable_model_feature_names.json",
]

def fail(message: str) -> None:
    print(f"[FAIL] {message}")
    sys.exit(1)

def pass_check(message: str) -> None:
    print(f"[OK] {message}")

def main() -> None:
    for relative_path in REQUIRED_FILES:
        path = ROOT / relative_path
        if not path.exists():
            fail(f"Missing required file: {relative_path}")
        pass_check(f"Found {relative_path}")

    compose_text = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    if "backend:" not in compose_text:
        fail("docker-compose.yml does not define backend service")
    if "frontend:" not in compose_text:
        fail("docker-compose.yml does not define frontend service")
    if "8000:8000" not in compose_text:
        fail("backend port 8000:8000 is not configured")
    if "8080:80" not in compose_text:
        fail("frontend port 8080:80 is not configured")

    backend_dockerfile = (ROOT / "app/backend/Dockerfile").read_text(encoding="utf-8")
    if "deployable_model_bundle.joblib" not in backend_dockerfile and "models/final" not in backend_dockerfile:
        fail("backend Dockerfile does not copy deployable model artifacts")
    if "best_model_bundle.joblib" in backend_dockerfile:
        fail("backend Dockerfile must not use best_model_bundle.joblib for deployment")

    frontend_dockerfile = (ROOT / "app/frontend/Dockerfile").read_text(encoding="utf-8")
    if "npm run build" not in frontend_dockerfile:
        fail("frontend Dockerfile does not build React frontend")
    if "nginx" not in frontend_dockerfile.lower():
        fail("frontend Dockerfile should serve production build with nginx")

    nginx_conf = (ROOT / "app/frontend/nginx.conf").read_text(encoding="utf-8")
    if "try_files" not in nginx_conf:
        fail("nginx.conf should support React SPA routing with try_files")

    print("\n[SleepFocus-AI] Stage 10 validation passed.")

if __name__ == "__main__":
    main()