from __future__ import annotations

import os
from pathlib import Path

import bentoml

from dss_core.forecasting import OccupancyForecaster, load_history
from dss_core.schemas import ForecastRequest


@bentoml.service(resources={"cpu": "2"}, traffic={"timeout": 120})
class OccupancyService:
    def __init__(self) -> None:
        root = Path(os.getenv("PROJECT_ROOT", "/app"))
        history = load_history(
            root / "data/raw/problem2/train_data.csv",
            root / "data/raw/problem2/target_data.csv",
        )
        self.forecaster = OccupancyForecaster(
            artifact_dir=root / "artifacts/problem2",
            history=history,
            precomputed_dir=root / "data/validation/problem2/future",
        )

    @bentoml.api
    def forecast(self, payload: ForecastRequest) -> dict:
        return self.forecaster.forecast(payload).model_dump(mode="json")

    @bentoml.api
    def metadata(self) -> dict:
        return {
            "models": {
                "sarima": "active",
                "lightgbm": "experimental",
                "xgboost": "experimental",
            },
            "training_end": self.forecaster.history.end.isoformat(),
        }
