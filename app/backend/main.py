"""FastAPI application for SleepFocus-AI deployable model serving."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from app.backend.config import settings
from app.backend.exceptions import validation_exception_handler
from app.backend.explanation_service import ExplanationService
from app.backend.model_service import ModelService
from app.backend.schemas import (
    ExplanationResponse,
    HealthResponse,
    ModelInfoResponse,
    PredictionRequest,
    PredictionResponse,
)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=settings.app_description,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(RequestValidationError, validation_exception_handler)

model_service = ModelService(settings)
explanation_service = ExplanationService(model_service)


@app.get("/health", response_model=HealthResponse)
def health() -> dict:
    return model_service.health()


@app.get("/model-info", response_model=ModelInfoResponse)
def model_info() -> dict:
    return model_service.get_model_info()


@app.post("/predict", response_model=PredictionResponse)
def predict(request: PredictionRequest) -> dict:
    try:
        return model_service.predict(request)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail={"code": "PREDICTION_ERROR", "message": str(exc)}) from exc


@app.post("/explain", response_model=ExplanationResponse)
def explain(request: PredictionRequest) -> dict:
    try:
        return explanation_service.explain(request)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail={"code": "EXPLANATION_ERROR", "message": str(exc)}) from exc
