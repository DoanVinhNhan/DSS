from __future__ import annotations

import os
from pathlib import Path

import joblib
import mlflow
import mlflow.pmdarima
import mlflow.sklearn
import pandas as pd
from mlflow import MlflowClient
from mlflow.models import infer_signature

from dss_core.booking_features import bookings_to_frame
from dss_core.schemas import BookingInput

ROOT = Path(__file__).resolve().parents[1]
TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
mlflow.set_tracking_uri(TRACKING_URI)
mlflow.set_experiment("hotel-dss-legacy-migration")


def register_cancellation() -> None:
    model_path = ROOT / "artifacts/problem1/stacking_pipeline.pkl"
    model = joblib.load(model_path)
    example_booking = BookingInput(arrival_date="2017-09-10")
    input_example, _ = bookings_to_frame([example_booking])
    output_example = pd.DataFrame({"cancel_probability": model.predict_proba(input_example)[:, 1]})
    signature = infer_signature(input_example, output_example)
    with mlflow.start_run(run_name="migrate-stacking-fast") as run:
        mlflow.log_params({"source": "DSS_Problem1.zip", "decision_threshold": 0.79})
        mlflow.log_metrics({"roc_auc": 0.9206788387685712, "f1": 0.7356633464961395})
        mlflow.sklearn.log_model(
            sk_model=model,
            name="model",
            input_example=input_example,
            signature=signature,
            registered_model_name="hotel-cancellation-classifier",
        )
        run_id = run.info.run_id
    client = MlflowClient()
    versions = client.search_model_versions(f"name='hotel-cancellation-classifier'")
    latest = max(versions, key=lambda version: int(version.version))
    client.set_registered_model_alias("hotel-cancellation-classifier", "champion", latest.version)
    client.set_model_version_tag("hotel-cancellation-classifier", latest.version, "source_run", run_id)


def register_sarima() -> None:
    model = joblib.load(ROOT / "artifacts/problem2/sarima.pkl")
    with mlflow.start_run(run_name="migrate-sarima"):
        mlflow.log_params({"source": "DSS_Problem2.zip", "training_end": "2017-08-31"})
        mlflow.pmdarima.log_model(
            pmdarima_model=model,
            name="model",
            registered_model_name="hotel-occupancy-sarima",
        )
    client = MlflowClient()
    versions = client.search_model_versions("name='hotel-occupancy-sarima'")
    latest = max(versions, key=lambda version: int(version.version))
    client.set_registered_model_alias("hotel-occupancy-sarima", "champion", latest.version)


if __name__ == "__main__":
    register_cancellation()
    register_sarima()
    print("Registered cancellation and SARIMA models in", TRACKING_URI)
