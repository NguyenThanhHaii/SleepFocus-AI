"""Model loading and prediction service for SleepFocus-AI."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from app.backend.config import Settings, settings
from app.backend.schemas import PredictionRequest
from app.backend.utils import (
    EXCLUDED_DEPLOYMENT_FEATURES,
    REQUIRED_INPUT_FIELDS,
    assign_performance_band,
    clamp_score,
    make_prediction_id,
    summarize_input_quality,
    to_missing_value,
)


class ModelService:
    """Service wrapper around the deployable model artifact."""

    def __init__(self, app_settings: Settings = settings) -> None:
        self.settings = app_settings
        self.model_path = app_settings.deployable_model_path
        self.metadata_path = app_settings.deployable_metadata_path
        self.feature_names_path = app_settings.deployable_feature_names_path
        self.bundle: dict[str, Any] | None = None
        self.model: Any | None = None
        self.preprocessor: Any | None = None
        self.metadata: dict[str, Any] = {}
        self.transformed_feature_names: list[str] = []
        self.load_error: str | None = None
        self.load()

    @property
    def model_loaded(self) -> bool:
        return self.model is not None and self.preprocessor is not None

    @property
    def input_features(self) -> list[str]:
        return list(self.metadata.get("features", []))

    @property
    def optional_fields(self) -> list[str]:
        return [feature for feature in self.input_features if feature not in REQUIRED_INPUT_FIELDS]

    def load(self) -> None:
        try:
            missing = [
                str(path)
                for path in [self.model_path, self.metadata_path, self.feature_names_path]
                if not path.exists()
            ]
            if missing:
                raise FileNotFoundError("Missing model artifacts: " + ", ".join(missing))

            self.bundle = joblib.load(self.model_path)
            self.model = self.bundle["model"]
            self.preprocessor = self.bundle["preprocessor"]
            self.metadata = json.loads(self.metadata_path.read_text(encoding="utf-8"))
            self.transformed_feature_names = json.loads(
                self.feature_names_path.read_text(encoding="utf-8")
            )

            scenario = self.metadata.get("scenario")
            if scenario != "deployable_feature":
                raise ValueError(
                    f"API default model must use deployable_feature, got {scenario!r}."
                )
            if self.metadata.get("contains_sleep_quality_score") is True:
                raise ValueError("Deployable API model must not use sleep_quality_score.")
            if any(feature in self.input_features for feature in EXCLUDED_DEPLOYMENT_FEATURES):
                raise ValueError("Deployable API model contains an excluded deployment feature.")

            self.load_error = None
        except Exception as exc:  # noqa: BLE001
            self.bundle = None
            self.model = None
            self.preprocessor = None
            self.metadata = {}
            self.transformed_feature_names = []
            self.load_error = str(exc)

    def health(self) -> dict[str, Any]:
        return {
            "status": "ok" if self.model_loaded else "degraded",
            "service": self.settings.app_name,
            "model_loaded": self.model_loaded,
            "model_role": self.metadata.get("model_role"),
            "scenario": self.metadata.get("scenario"),
            "version": self.settings.app_version,
            "load_error": self.load_error,
        }

    def get_model_info(self) -> dict[str, Any]:
        test_metrics = self.metadata.get("test_metrics", {}) if self.metadata else {}
        return {
            "project": "SleepFocus-AI",
            "target": self.metadata.get("target", "cognitive_performance_score"),
            "model_role": self.metadata.get("model_role"),
            "scenario": self.metadata.get("scenario"),
            "model_family": self.metadata.get("model_family"),
            "model_artifact": self.model_path.name,
            "metrics": {
                "test_mae": float(test_metrics.get("test_mae", np.nan)),
                "test_rmse": float(test_metrics.get("test_rmse", np.nan)),
                "test_r2": float(test_metrics.get("test_r2", np.nan)),
            },
            "uncertainty_policy": {
                "estimated_error_mae": self.estimated_error_mae(),
                "range_method": "prediction +/- test_mae",
                "note": self.settings.uncertainty_note,
            },
            "feature_policy": {
                "excluded_from_deployment": EXCLUDED_DEPLOYMENT_FEATURES,
                "reason": "Avoids rule-derived or hard-to-collect features for prototype deployment.",
            },
            "input_features": self.input_features,
            "required_fields": REQUIRED_INPUT_FIELDS,
            "optional_fields": self.optional_fields,
            "limitations": [
                "Synthetic dataset",
                "Not for medical diagnosis",
                "Not a replacement for healthcare professionals",
                "Prediction is an educational prototype output",
            ],
        }

    def request_to_dataframe(self, request: PredictionRequest) -> tuple[pd.DataFrame, list[str]]:
        payload = request.model_dump()
        row: dict[str, Any] = {}
        missing_inputs: list[str] = []

        for feature in self.input_features:
            value = payload.get(feature)
            if value is None:
                missing_inputs.append(feature)
            row[feature] = to_missing_value(value)

        return pd.DataFrame([row], columns=self.input_features), missing_inputs

    @staticmethod
    def _as_dense_array(data: Any) -> Any:
        if hasattr(data, "toarray"):
            return data.toarray()
        return data

    def predict_score(self, request: PredictionRequest) -> tuple[float, list[str]]:
        if not self.model_loaded:
            raise RuntimeError(self.load_error or "Model is not loaded.")

        raw_df, missing_inputs = self.request_to_dataframe(request)
        transformed = self.preprocessor.transform(raw_df)
        transformed = self._as_dense_array(transformed)
        prediction = self.model.predict(transformed)[0]
        score = round(clamp_score(float(prediction)), 4)
        return score, missing_inputs

    def estimated_error_mae(self) -> float:
        test_metrics = self.metadata.get("test_metrics", {}) if self.metadata else {}
        mae = test_metrics.get("test_mae")
        if mae is None or not np.isfinite(float(mae)):
            return float("nan")
        return round(float(mae), 4)

    def estimated_score_range(self, score: float) -> dict[str, float]:
        mae = self.estimated_error_mae()
        if not np.isfinite(mae):
            return {"lower": float("nan"), "upper": float("nan")}
        return {
            "lower": round(clamp_score(score - mae), 4),
            "upper": round(clamp_score(score + mae), 4),
        }

    def predict(self, request: PredictionRequest) -> dict[str, Any]:
        score, missing_inputs = self.predict_score(request)
        input_quality, warnings = summarize_input_quality(missing_inputs)

        return {
            "prediction_id": make_prediction_id(),
            "predicted_cognitive_performance_score": score,
            "performance_band": assign_performance_band(score),
            "estimated_error_mae": self.estimated_error_mae(),
            "estimated_score_range": self.estimated_score_range(score),
            "uncertainty_note": self.settings.uncertainty_note,
            "model_role": self.metadata.get("model_role", "prototype_candidate"),
            "scenario": self.metadata.get("scenario", "deployable_feature"),
            "model_family": self.metadata.get("model_family", "unknown"),
            "input_feature_count": len(self.input_features),
            "missing_input_count": len(missing_inputs),
            "missing_inputs": missing_inputs,
            "input_quality": input_quality,
            "warnings": warnings,
            "disclaimer": self.settings.service_disclaimer,
        }
