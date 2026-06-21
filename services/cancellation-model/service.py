from __future__ import annotations

import os
from pathlib import Path

import bentoml
from pydantic import BaseModel, Field

from dss_core.cancellation import CancellationPredictor
from dss_core.schemas import BookingInput


class PredictPayload(BaseModel):
    records: list[BookingInput] = Field(min_length=1, max_length=5000)


@bentoml.service(resources={"cpu": "2"}, traffic={"timeout": 120})
class CancellationService:
    def __init__(self) -> None:
        model_path = Path(os.getenv("CANCELLATION_MODEL_PATH", "/app/artifacts/problem1/stacking_pipeline.pkl"))
        threshold = float(os.getenv("CANCELLATION_THRESHOLD", "0.79"))
        self.predictor = CancellationPredictor(model_path, threshold=threshold)

    @bentoml.api
    def predict(self, payload: PredictPayload) -> dict:
        predictions = self.predictor.predict(payload.records)
        return {"predictions": [prediction.model_dump(mode="json") for prediction in predictions]}

    @bentoml.api
    def metadata(self) -> dict:
        return {
            "name": self.predictor.model_name,
            "version": self.predictor.model_version,
            "artifact_sha256": self.predictor.model_hash,
            "threshold": self.predictor.threshold,
        }
