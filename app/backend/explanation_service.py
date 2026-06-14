"""Prediction explanation service for SleepFocus-AI."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

import numpy as np

from app.backend.config import settings
from app.backend.model_service import ModelService
from app.backend.schemas import PredictionRequest
from app.backend.utils import display_feature_name, infer_input_feature


class ExplanationService:
    """Compute local SHAP explanations for a single deployable-model prediction."""

    def __init__(self, model_service: ModelService) -> None:
        self.model_service = model_service
        self.explainer: Any | None = None
        self.explainer_error: str | None = None

    def _get_explainer(self):
        if self.explainer is not None:
            return self.explainer
        try:
            import shap  # Imported lazily to keep /predict lightweight.

            self.explainer = shap.TreeExplainer(self.model_service.model)
            self.explainer_error = None
        except Exception as exc:  # noqa: BLE001
            self.explainer = None
            self.explainer_error = str(exc)
        return self.explainer

    def _shap_contributions(self, request: PredictionRequest) -> list[dict[str, Any]]:
        explainer = self._get_explainer()
        if explainer is None:
            return []

        raw_df, _ = self.model_service.request_to_dataframe(request)
        transformed = self.model_service.preprocessor.transform(raw_df)
        transformed = self.model_service._as_dense_array(transformed)
        shap_values = explainer.shap_values(transformed)
        values = np.asarray(shap_values)[0]

        input_features = self.model_service.input_features
        transformed_names = self.model_service.transformed_feature_names

        grouped: dict[str, float] = defaultdict(float)
        for transformed_name, contribution in zip(transformed_names, values):
            input_feature = infer_input_feature(transformed_name, input_features)
            grouped[input_feature] += float(contribution)

        return [
            {
                "feature": feature,
                "display_name": display_feature_name(feature),
                "contribution": round(value, 4),
                "direction": "increases_prediction" if value >= 0 else "decreases_prediction",
            }
            for feature, value in grouped.items()
            if abs(value) > 1e-9
        ]

    def explain(self, request: PredictionRequest, top_k: int = 5) -> dict[str, Any]:
        prediction = self.model_service.predict(request)

        try:
            contributions = self._shap_contributions(request)
        except Exception as exc:  # noqa: BLE001
            self.explainer_error = str(exc)
            contributions = []

        if not contributions:
            explanation_method = "unavailable"
            top_positive: list[dict[str, Any]] = []
            top_negative: list[dict[str, Any]] = []
            note = "Explanation is temporarily unavailable. " + settings.explanation_note
        else:
            explanation_method = "shap_tree_explainer"
            top_positive = sorted(
                [item for item in contributions if item["contribution"] > 0],
                key=lambda item: item["contribution"],
                reverse=True,
            )[:top_k]
            top_negative = sorted(
                [item for item in contributions if item["contribution"] < 0],
                key=lambda item: item["contribution"],
            )[:top_k]
            note = settings.explanation_note

        return {
            **prediction,
            "explanation_method": explanation_method,
            "top_positive_factors": top_positive,
            "top_negative_factors": top_negative,
            "explanation_note": note,
        }
