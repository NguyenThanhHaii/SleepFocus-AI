"""FastAPI backend placeholder for SleepFocus-AI.

The real prediction endpoint will be implemented after Stage 4 exports a final model.
"""

from fastapi import FastAPI

app = FastAPI(title="SleepFocus-AI API", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    """Return API health status."""
    return {"status": "ok", "service": "SleepFocus-AI API"}
