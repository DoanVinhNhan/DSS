from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import numpy as np

from .booking_features import bookings_to_frame
from .constants import RISK_THRESHOLDS_DEFAULT
from .schemas import BookingInput, CancellationPrediction, ModelTrace, RiskLevel
from .utils import sha256_file


class CancellationPredictor:
    def __init__(
        self,
        model_path: str | Path,
        *,
        threshold: float = RISK_THRESHOLDS_DEFAULT["very_high"],
        model_name: str = "hotel-cancellation-classifier",
        model_version: str = "legacy-fast-v1",
    ) -> None:
        self.model_path = Path(model_path)
        self.threshold = threshold
        self.model_name = model_name
        self.model_version = model_version
        self._model: Any | None = None
        self._hash: str | None = None

    @property
    def model(self) -> Any:
        if self._model is None:
            self._model = joblib.load(self.model_path)
            # Avoid nested process pools in API workers. The training artifact was saved
            # with n_jobs=-1, which is useful for experiments but undesirable in a
            # multi-worker serving process and can delay interpreter shutdown.
            try:
                stack = self._model.named_steps.get("model")
                for estimator in getattr(stack, "estimators_", []):
                    if hasattr(estimator, "set_params") and "n_jobs" in estimator.get_params(deep=False):
                        estimator.set_params(n_jobs=1)
                for _, estimator in getattr(stack, "estimators", []):
                    if hasattr(estimator, "set_params") and "n_jobs" in estimator.get_params(deep=False):
                        estimator.set_params(n_jobs=1)
            except Exception:
                # Serving must remain compatible with legacy artifacts whose internal
                # estimator layout may differ between scikit-learn versions.
                pass
        return self._model

    @property
    def model_hash(self) -> str:
        if self._hash is None:
            self._hash = sha256_file(self.model_path)
        return self._hash

    @staticmethod
    def risk_level(probability: float) -> RiskLevel:
        if probability >= RISK_THRESHOLDS_DEFAULT["very_high"]:
            return "very_high"
        if probability >= RISK_THRESHOLDS_DEFAULT["high"]:
            return "high"
        if probability >= RISK_THRESHOLDS_DEFAULT["medium"]:
            return "medium"
        return "low"

    def predict(self, bookings: list[BookingInput]) -> list[CancellationPrediction]:
        frame, warnings = bookings_to_frame(bookings)
        probabilities = np.asarray(self.model.predict_proba(frame))[:, 1]
        trace = ModelTrace(
            name=self.model_name,
            version=self.model_version,
            artifact_sha256=self.model_hash,
            source="local",
        )
        return [
            CancellationPrediction(
                cancel_probability=float(probability),
                predicted_class=int(probability >= self.threshold),
                threshold=self.threshold,
                risk_level=self.risk_level(float(probability)),
                warnings=row_warnings,
                model=trace,
            )
            for probability, row_warnings in zip(probabilities, warnings, strict=True)
        ]
