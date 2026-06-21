from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from .constants import OCCUPANCY_THRESHOLDS_DEFAULT, TREE_FORECAST_COLUMNS
from .holidays import portugal_holidays
from .schemas import ForecastPoint, ForecastRequest, ForecastResponse, ModelTrace, OccupancyLevel
from .utils import sha256_file


@dataclass(frozen=True)
class HistoryData:
    frame: pd.DataFrame

    @property
    def start(self) -> date:
        return self.frame["date"].min().date()

    @property
    def end(self) -> date:
        return self.frame["date"].max().date()


def load_history(train_path: str | Path, target_path: str | Path) -> HistoryData:
    def read(path: str | Path) -> pd.DataFrame:
        frame = pd.read_csv(path)
        if frame.shape[1] < 2:
            raise ValueError(f"Tệp lịch sử không hợp lệ: {path}")
        frame = frame.iloc[:, :2].copy()
        frame.columns = ["date", "occupied_rooms"]
        frame["date"] = pd.to_datetime(frame["date"])
        frame["occupied_rooms"] = pd.to_numeric(frame["occupied_rooms"], errors="raise")
        return frame

    frame = (
        pd.concat([read(train_path), read(target_path)], ignore_index=True)
        .sort_values("date")
        .drop_duplicates("date", keep="last")
        .reset_index(drop=True)
    )
    expected = pd.date_range(frame["date"].min(), frame["date"].max(), freq="D")
    missing = expected.difference(frame["date"])
    if len(missing):
        raise ValueError(f"Chuỗi công suất thiếu {len(missing)} ngày.")
    return HistoryData(frame=frame)


def occupancy_level(rate: float) -> OccupancyLevel:
    if rate >= OCCUPANCY_THRESHOLDS_DEFAULT["critical"]:
        return "critical"
    if rate >= OCCUPANCY_THRESHOLDS_DEFAULT["high"]:
        return "high"
    if rate >= OCCUPANCY_THRESHOLDS_DEFAULT["medium"]:
        return "medium"
    return "low"


class OccupancyForecaster:
    def __init__(
        self,
        *,
        artifact_dir: str | Path,
        history: HistoryData,
        precomputed_dir: str | Path | None = None,
    ) -> None:
        self.artifact_dir = Path(artifact_dir)
        self.history = history
        self.precomputed_dir = Path(precomputed_dir) if precomputed_dir else None
        self._models: dict[str, Any] = {}
        self._hashes: dict[str, str] = {}

    def _path(self, model_id: str) -> Path:
        return self.artifact_dir / f"{model_id}.pkl"

    def _load(self, model_id: str) -> Any:
        if model_id not in self._models:
            self._models[model_id] = joblib.load(self._path(model_id))
        return self._models[model_id]

    def _trace(self, model_id: str) -> ModelTrace:
        path = self._path(model_id)
        if model_id not in self._hashes:
            self._hashes[model_id] = sha256_file(path)
        return ModelTrace(
            name="hotel-occupancy-forecaster",
            version=f"{model_id}-legacy-v1",
            artifact_sha256=self._hashes[model_id],
            source="local",
        )

    def forecast(self, request: ForecastRequest) -> ForecastResponse:
        model_id = request.model_id
        if request.mode == "precomputed" or model_id == "precomputed":
            return self._forecast_precomputed(request)
        if model_id == "sarima":
            values, start = self._forecast_sarima(request)
            experimental = False
        elif model_id in {"lightgbm", "xgboost"}:
            values, start = self._forecast_tree(model_id, request)
            experimental = True
        else:
            raise ValueError(f"Mô hình dự báo không được hỗ trợ: {model_id}")
        return self._response(model_id, request, start, values, experimental=experimental)

    def _resolve_start(self, request: ForecastRequest) -> date:
        minimum = self.history.end + timedelta(days=1)
        start = request.start_date or minimum
        if start < minimum:
            raise ValueError(
                f"Dự báo live chỉ hỗ trợ từ {minimum.isoformat()} trở đi; nhận {start.isoformat()}."
            )
        return start

    def _forecast_sarima(self, request: ForecastRequest) -> tuple[list[float], date]:
        model = self._load("sarima")
        start = self._resolve_start(request)
        offset = (start - self.history.end).days - 1
        total_periods = offset + request.horizon
        predictions = np.asarray(model.predict(n_periods=total_periods), dtype=float)
        return np.maximum(predictions[offset:], 0).tolist(), start

    def _forecast_tree(self, model_id: str, request: ForecastRequest) -> tuple[list[float], date]:
        model = self._load(model_id)
        start = self._resolve_start(request)
        offset = (start - self.history.end).days - 1
        end = start + timedelta(days=request.horizon - 1)
        total_horizon = (end - self.history.end).days
        history = self.history.frame.set_index("date")["occupied_rooms"].astype(float).copy()
        holiday_dates = portugal_holidays(range(self.history.end.year, end.year + 1))
        all_predictions: list[tuple[pd.Timestamp, float]] = []

        for step in range(1, total_horizon + 1):
            forecast_date = pd.Timestamp(self.history.end + timedelta(days=step))
            lag_1_date = forecast_date - pd.Timedelta(days=1)
            lag_7_date = forecast_date - pd.Timedelta(days=7)
            feature = pd.DataFrame(
                [[
                    forecast_date.dayofweek,
                    forecast_date.day,
                    forecast_date.month,
                    int(forecast_date.dayofweek >= 5),
                    int(forecast_date.date() in holiday_dates),
                    float(history.loc[lag_1_date]),
                    float(history.loc[lag_7_date]),
                ]],
                columns=TREE_FORECAST_COLUMNS,
            )
            prediction = max(0.0, float(model.predict(feature)[0]))
            history.loc[forecast_date] = prediction
            all_predictions.append((forecast_date, prediction))

        selected = [value for _, value in all_predictions[offset : offset + request.horizon]]
        return selected, start

    def _forecast_precomputed(self, request: ForecastRequest) -> ForecastResponse:
        if self.precomputed_dir is None:
            raise ValueError("Chưa cấu hình thư mục dự báo lưu sẵn.")
        model_id = "sarima" if request.model_id == "precomputed" else request.model_id
        path = self.precomputed_dir / f"{model_id}.csv"
        frame = pd.read_csv(path)
        frame["date"] = pd.to_datetime(frame["date"])
        start = request.start_date or frame["date"].min().date()
        selected = frame[frame["date"] >= pd.Timestamp(start)].head(request.horizon)
        if len(selected) != request.horizon:
            raise ValueError("Dữ liệu dự báo lưu sẵn không đủ cho khoảng yêu cầu.")
        values = selected["prediction"].astype(float).tolist()
        return self._response(model_id, request, start, values, experimental=False)

    def _response(
        self,
        model_id: str,
        request: ForecastRequest,
        start: date,
        values: list[float],
        *,
        experimental: bool,
    ) -> ForecastResponse:
        points = []
        for index, value in enumerate(values):
            point_date = start + timedelta(days=index)
            rate = value / request.capacity
            points.append(
                ForecastPoint(
                    date=point_date,
                    predicted_rooms=value,
                    capacity=request.capacity,
                    occupancy_rate=rate,
                    occupancy_level=occupancy_level(rate),
                )
            )
        return ForecastResponse(
            model_id=model_id,
            model=self._trace(model_id),
            training_end=self.history.end,
            start_date=start,
            horizon=len(points),
            experimental=experimental,
            points=points,
        )
