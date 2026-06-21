from __future__ import annotations

from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

HotelType = Literal["City Hotel", "Resort Hotel"]
RiskLevel = Literal["low", "medium", "high", "very_high"]
OccupancyLevel = Literal["low", "medium", "high", "critical"]
ForecastModel = Literal["sarima", "lightgbm", "xgboost", "precomputed"]


class BookingInput(BaseModel):
    """Business-facing booking payload.

    Date-derived and aggregate features are generated server-side so the browser never
    needs to know the exact training schema.
    """

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    hotel: HotelType = "City Hotel"
    arrival_date: date
    lead_time: int = Field(default=30, ge=0, le=1000)
    stays_in_weekend_nights: int = Field(default=1, ge=0, le=30)
    stays_in_week_nights: int = Field(default=2, ge=0, le=60)
    adults: int = Field(default=2, ge=0, le=20)
    children: float = Field(default=0, ge=0, le=20)
    babies: int = Field(default=0, ge=0, le=10)
    meal: str = "BB"
    country: str = "PRT"
    market_segment: str = "Online TA"
    distribution_channel: str = "TA/TO"
    is_repeated_guest: int = Field(default=0, ge=0, le=1)
    previous_cancellations: int = Field(default=0, ge=0, le=100)
    previous_bookings_not_canceled: int = Field(default=0, ge=0, le=100)
    reserved_room_type: str = "A"
    assigned_room_type: str | None = None
    booking_changes: int = Field(default=0, ge=0, le=100)
    deposit_type: str = "No Deposit"
    agent: float | None = None
    company: float | None = None
    days_in_waiting_list: int = Field(default=0, ge=0, le=1000)
    customer_type: str = "Transient"
    adr: float = Field(default=100.0, ge=0, le=10000)
    required_car_parking_spaces: int = Field(default=0, ge=0, le=10)
    total_of_special_requests: int = Field(default=0, ge=0, le=20)

    @model_validator(mode="after")
    def validate_business_constraints(self) -> "BookingInput":
        if self.adults + self.children + self.babies <= 0:
            raise ValueError("Booking phải có ít nhất một khách.")
        if self.stays_in_weekend_nights + self.stays_in_week_nights <= 0:
            raise ValueError("Booking phải có ít nhất một đêm lưu trú.")
        return self


class ModelTrace(BaseModel):
    name: str
    version: str
    artifact_sha256: str | None = None
    source: Literal["local", "mlflow", "remote"] = "local"


class CancellationPrediction(BaseModel):
    cancel_probability: float = Field(ge=0, le=1)
    predicted_class: int = Field(ge=0, le=1)
    threshold: float = Field(ge=0, le=1)
    risk_level: RiskLevel
    warnings: list[str] = Field(default_factory=list)
    model: ModelTrace


class ForecastRequest(BaseModel):
    model_id: ForecastModel = "sarima"
    start_date: date | None = None
    horizon: int = Field(default=30, ge=1, le=365)
    capacity: int = Field(default=450, ge=1, le=10000)
    mode: Literal["live", "precomputed"] = "live"


class ForecastPoint(BaseModel):
    date: date
    predicted_rooms: float = Field(ge=0)
    capacity: int = Field(ge=1)
    occupancy_rate: float = Field(ge=0)
    occupancy_level: OccupancyLevel


class ForecastResponse(BaseModel):
    model_id: str
    model: ModelTrace
    training_end: date
    start_date: date
    horizon: int
    experimental: bool = False
    points: list[ForecastPoint]


class Recommendation(BaseModel):
    accept_booking: bool
    confirmation_channel: str
    deposit_required: bool
    overbooking_policy: str
    watchlist: bool
    reason_codes: list[str]
    message: str


class AnalysisTrace(BaseModel):
    request_id: str
    created_at: datetime
    cancellation_model: ModelTrace
    occupancy_model: ModelTrace
    decision_policy_version: str


class FullAnalysisResponse(BaseModel):
    booking: BookingInput
    cancellation: CancellationPrediction
    occupancy: ForecastResponse
    max_occupancy_rate: float
    max_occupancy_level: OccupancyLevel
    critical_dates: list[date]
    recommendation: Recommendation
    trace: AnalysisTrace


class HealthStatus(BaseModel):
    status: Literal["ok", "degraded", "error"]
    service: str
    details: dict[str, Any] = Field(default_factory=dict)
