from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

import yaml

from .schemas import (
    AnalysisTrace,
    BookingInput,
    CancellationPrediction,
    ForecastResponse,
    FullAnalysisResponse,
    OccupancyLevel,
    Recommendation,
)

_LEVEL_ORDER = {"low": 0, "medium": 1, "high": 2, "critical": 3}


class DecisionPolicy:
    def __init__(self, policy_path: str | Path) -> None:
        payload = yaml.safe_load(Path(policy_path).read_text(encoding="utf-8"))
        self.version = str(payload["version"])
        self.rules = payload["rules"]

    def recommend(
        self,
        cancellation: CancellationPrediction,
        occupancy: ForecastResponse,
    ) -> tuple[Recommendation, float, OccupancyLevel, list]:
        if not occupancy.points:
            raise ValueError("Không có dự báo công suất để ra quyết định.")
        max_point = max(occupancy.points, key=lambda point: point.occupancy_rate)
        max_level: OccupancyLevel = max_point.occupancy_level
        critical_dates = [
            point.date
            for point in occupancy.points
            if _LEVEL_ORDER[point.occupancy_level] >= _LEVEL_ORDER[max_level]
        ]
        rule = self.rules[cancellation.risk_level][max_level]
        recommendation = Recommendation(
            accept_booking=bool(rule["accept_booking"]),
            confirmation_channel=str(rule["confirmation_channel"]),
            deposit_required=bool(rule["deposit_required"]),
            overbooking_policy=str(rule["overbooking_policy"]),
            watchlist=bool(rule["watchlist"]),
            reason_codes=list(rule["reason_codes"]),
            message=str(rule["message"]),
        )
        return recommendation, max_point.occupancy_rate, max_level, critical_dates

    def build_response(
        self,
        booking: BookingInput,
        cancellation: CancellationPrediction,
        occupancy: ForecastResponse,
    ) -> FullAnalysisResponse:
        recommendation, max_rate, max_level, critical_dates = self.recommend(cancellation, occupancy)
        return FullAnalysisResponse(
            booking=booking,
            cancellation=cancellation,
            occupancy=occupancy,
            max_occupancy_rate=max_rate,
            max_occupancy_level=max_level,
            critical_dates=critical_dates,
            recommendation=recommendation,
            trace=AnalysisTrace(
                request_id=str(uuid4()),
                created_at=datetime.now(timezone.utc),
                cancellation_model=cancellation.model,
                occupancy_model=occupancy.model,
                decision_policy_version=self.version,
            ),
        )


def booking_forecast_horizon(booking: BookingInput) -> int:
    return booking.stays_in_weekend_nights + booking.stays_in_week_nights


def booking_forecast_start(booking: BookingInput):
    # Dữ liệu huấn luyện hiện tại biểu diễn đêm đầu tiên tại arrival_date + 1 ngày.
    return booking.arrival_date + timedelta(days=1)
