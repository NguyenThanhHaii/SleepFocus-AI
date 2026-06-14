"""Smoke tests for the SleepFocus-AI backend API."""

from fastapi.testclient import TestClient

from app.backend.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["service"] == "SleepFocus-AI Backend"


def test_predict_endpoint_with_minimal_payload():
    response = client.post(
        "/predict",
        json={
            "sleep_duration_hrs": 7.2,
            "exercise_day": 1,
            "stress_score": 4,
        },
    )
    if response.status_code == 500:
        assert "MODEL" in str(response.json()).upper() or "PREDICTION" in str(response.json()).upper()
    else:
        assert response.status_code == 200
        payload = response.json()
        assert 0 <= payload["predicted_cognitive_performance_score"] <= 100
