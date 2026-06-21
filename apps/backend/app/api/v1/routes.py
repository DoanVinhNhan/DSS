from __future__ import annotations

import csv
import io
from typing import Annotated

import pandas as pd
import yaml
from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from dss_core.schemas import (
    BookingInput,
    CancellationPrediction,
    ForecastRequest,
    ForecastResponse,
    FullAnalysisResponse,
    HealthStatus,
)

from app.core.settings import Settings, get_settings
from app.infrastructure.audit import AuditRepository

router = APIRouter()


class CancellationBatchRequest(BaseModel):
    records: list[BookingInput] = Field(min_length=1, max_length=5000)


class CancellationBatchResponse(BaseModel):
    predictions: list[CancellationPrediction]


class FullAnalysisRequest(BaseModel):
    booking: BookingInput
    forecast_model: str = "sarima"
    capacity: int = Field(default=450, ge=1, le=10000)


def get_gateway(request: Request):
    return request.app.state.gateway


def get_audit(request: Request) -> AuditRepository:
    return request.app.state.audit


@router.get("/health", response_model=HealthStatus)
async def health(request: Request) -> HealthStatus:
    settings: Settings = request.app.state.settings
    return HealthStatus(
        status="ok",
        service="hotel-dss-backend",
        details={"serving_mode": settings.serving_mode, "environment": settings.environment},
    )


@router.get("/models")
async def models(settings: Annotated[Settings, Depends(get_settings)]) -> dict:
    payload = yaml.safe_load((settings.config_root / "model_manifest.yaml").read_text(encoding="utf-8"))
    return payload


@router.post("/cancellations/predict", response_model=CancellationPrediction)
async def predict_cancellation(
    booking: BookingInput,
    gateway=Depends(get_gateway),
    audit: AuditRepository = Depends(get_audit),
) -> CancellationPrediction:
    try:
        result = await gateway.predict_cancellation(booking)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    audit.add("single-prediction", "cancellation_prediction", result.model_dump(mode="json"))
    return result


@router.post("/cancellations/batch", response_model=CancellationBatchResponse)
async def predict_cancellation_batch(
    payload: CancellationBatchRequest,
    gateway=Depends(get_gateway),
) -> CancellationBatchResponse:
    predictions = [await gateway.predict_cancellation(record) for record in payload.records]
    return CancellationBatchResponse(predictions=predictions)


@router.post("/cancellations/batch-csv")
async def predict_cancellation_csv(
    file: UploadFile = File(...),
    gateway=Depends(get_gateway),
):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Chỉ chấp nhận tệp CSV.")
    raw = await file.read()
    try:
        frame = pd.read_csv(io.BytesIO(raw))
        records = [BookingInput.model_validate(record) for record in frame.to_dict(orient="records")]
        predictions = [await gateway.predict_cancellation(record) for record in records]
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=422, detail=f"CSV không hợp lệ: {exc}") from exc

    output = frame.copy()
    output["cancel_probability"] = [p.cancel_probability for p in predictions]
    output["predicted_class"] = [p.predicted_class for p in predictions]
    output["risk_level"] = [p.risk_level for p in predictions]
    output["threshold"] = [p.threshold for p in predictions]
    buffer = io.StringIO()
    output.to_csv(buffer, index=False)
    response = StreamingResponse(iter([buffer.getvalue()]), media_type="text/csv")
    response.headers["Content-Disposition"] = 'attachment; filename="booking_predictions.csv"'
    return response


@router.post("/occupancy/forecast", response_model=ForecastResponse)
async def forecast_occupancy(
    payload: ForecastRequest,
    gateway=Depends(get_gateway),
) -> ForecastResponse:
    try:
        return await gateway.forecast_occupancy(payload)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/decisions/full-analysis", response_model=FullAnalysisResponse)
async def full_analysis(
    payload: FullAnalysisRequest,
    gateway=Depends(get_gateway),
    audit: AuditRepository = Depends(get_audit),
) -> FullAnalysisResponse:
    try:
        result = await gateway.full_analysis(payload.booking, payload.forecast_model, payload.capacity)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    audit.add(result.trace.request_id, "full_analysis", result.model_dump(mode="json"))
    return result


@router.get("/audit/recent")
async def recent_audit(
    limit: int = Query(default=20, ge=1, le=200),
    audit: AuditRepository = Depends(get_audit),
):
    return {"events": audit.recent(limit)}
