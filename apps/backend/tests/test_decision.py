from datetime import date
from pathlib import Path

from dss_core.decision import DecisionPolicy
from dss_core.schemas import (
    BookingInput,
    CancellationPrediction,
    ForecastPoint,
    ForecastResponse,
    ModelTrace,
)


def test_decision_policy_high_risk_critical_occupancy():
    root = Path(__file__).resolve().parents[3]
    policy = DecisionPolicy(root / "configs" / "decision_rules.yaml")
    trace = ModelTrace(name="test", version="1")
    cancellation = CancellationPrediction(
        cancel_probability=0.9,
        predicted_class=1,
        threshold=0.79,
        risk_level="very_high",
        model=trace,
    )
    forecast = ForecastResponse(
        model_id="sarima",
        model=trace,
        training_end=date(2017, 8, 31),
        start_date=date(2017, 9, 1),
        horizon=1,
        points=[
            ForecastPoint(
                date=date(2017, 9, 1),
                predicted_rooms=440,
                capacity=450,
                occupancy_rate=440 / 450,
                occupancy_level="critical",
            )
        ],
    )
    recommendation, _, _, _ = policy.recommend(cancellation, forecast)
    assert recommendation.accept_booking is False
    assert recommendation.deposit_required is True
