from datetime import date

import pytest
from pathlib import Path

from dss_core.cancellation import CancellationPredictor
from dss_core.forecasting import OccupancyForecaster, load_history
from dss_core.schemas import BookingInput, ForecastRequest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.slow
def test_real_cancellation_artifact():
    predictor = CancellationPredictor(ROOT / "artifacts/problem1/stacking_pipeline.pkl")
    result = predictor.predict([BookingInput(arrival_date=date(2017, 9, 10))])[0]
    assert 0 <= result.cancel_probability <= 1


@pytest.mark.slow
def test_real_sarima_artifact():
    history = load_history(
        ROOT / "data/raw/problem2/train_data.csv",
        ROOT / "data/raw/problem2/target_data.csv",
    )
    forecaster = OccupancyForecaster(artifact_dir=ROOT / "artifacts/problem2", history=history)
    response = forecaster.forecast(ForecastRequest(model_id="sarima", horizon=3, capacity=450))
    assert len(response.points) == 3
    assert response.points[0].date == date(2017, 9, 1)
