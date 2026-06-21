from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from dss_core.cancellation import CancellationPredictor
from dss_core.decision import DecisionPolicy, booking_forecast_horizon, booking_forecast_start
from dss_core.forecasting import OccupancyForecaster, load_history
from dss_core.schemas import (
    BookingInput,
    CancellationPrediction,
    ForecastRequest,
    ForecastResponse,
    FullAnalysisResponse,
)

from app.core.settings import Settings


class LocalGateway:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.cancellation = CancellationPredictor(
            settings.artifact_root / "problem1" / "stacking_pipeline.pkl",
            threshold=0.79,
        )
        history = load_history(
            settings.data_root / "raw" / "problem2" / "train_data.csv",
            settings.data_root / "raw" / "problem2" / "target_data.csv",
        )
        self.occupancy = OccupancyForecaster(
            artifact_dir=settings.artifact_root / "problem2",
            history=history,
            precomputed_dir=settings.data_root / "validation" / "problem2" / "future",
        )
        self.policy = DecisionPolicy(settings.config_root / "decision_rules.yaml")

    async def predict_cancellation(self, booking: BookingInput) -> CancellationPrediction:
        return self.cancellation.predict([booking])[0]

    async def forecast_occupancy(self, request: ForecastRequest) -> ForecastResponse:
        return self.occupancy.forecast(request)

    async def full_analysis(self, booking: BookingInput, model_id: str, capacity: int) -> FullAnalysisResponse:
        cancellation = await self.predict_cancellation(booking)
        occupancy = await self.forecast_occupancy(
            ForecastRequest(
                model_id=model_id,
                start_date=booking_forecast_start(booking),
                horizon=booking_forecast_horizon(booking),
                capacity=capacity,
            )
        )
        return self.policy.build_response(booking, cancellation, occupancy)


class RemoteGateway:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.policy = DecisionPolicy(settings.config_root / "decision_rules.yaml")
        self.client = httpx.AsyncClient(timeout=60)

    async def predict_cancellation(self, booking: BookingInput) -> CancellationPrediction:
        response = await self.client.post(
            f"{self.settings.cancellation_service_url}/predict",
            json={"records": [booking.model_dump(mode="json")]},
        )
        response.raise_for_status()
        payload = response.json()
        return CancellationPrediction.model_validate(payload["predictions"][0])

    async def forecast_occupancy(self, request: ForecastRequest) -> ForecastResponse:
        response = await self.client.post(
            f"{self.settings.occupancy_service_url}/forecast",
            json=request.model_dump(mode="json"),
        )
        response.raise_for_status()
        return ForecastResponse.model_validate(response.json())

    async def full_analysis(self, booking: BookingInput, model_id: str, capacity: int) -> FullAnalysisResponse:
        cancellation = await self.predict_cancellation(booking)
        occupancy = await self.forecast_occupancy(
            ForecastRequest(
                model_id=model_id,
                start_date=booking_forecast_start(booking),
                horizon=booking_forecast_horizon(booking),
                capacity=capacity,
            )
        )
        return self.policy.build_response(booking, cancellation, occupancy)


@dataclass
class GatewayContainer:
    gateway: LocalGateway | RemoteGateway


def build_gateway(settings: Settings) -> GatewayContainer:
    if settings.serving_mode.lower() == "remote":
        return GatewayContainer(gateway=RemoteGateway(settings))
    return GatewayContainer(gateway=LocalGateway(settings))
