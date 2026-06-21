"""Shared Hotel DSS business and inference package."""

from .schemas import (
    BookingInput,
    CancellationPrediction,
    ForecastPoint,
    ForecastRequest,
    ForecastResponse,
    FullAnalysisResponse,
)

__all__ = [
    "BookingInput",
    "CancellationPrediction",
    "ForecastPoint",
    "ForecastRequest",
    "ForecastResponse",
    "FullAnalysisResponse",
]
