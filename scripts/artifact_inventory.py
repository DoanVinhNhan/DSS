from __future__ import annotations

import json
from pathlib import Path

import joblib

from dss_core.utils import sha256_file

ROOT = Path(__file__).resolve().parents[1]
artifacts = [
    ROOT / "artifacts/problem1/stacking_pipeline.pkl",
    ROOT / "artifacts/problem2/sarima.pkl",
    ROOT / "artifacts/problem2/lightgbm.pkl",
    ROOT / "artifacts/problem2/xgboost.pkl",
]

inventory = []
for path in artifacts:
    model = joblib.load(path)
    inventory.append(
        {
            "path": str(path.relative_to(ROOT)),
            "bytes": path.stat().st_size,
            "sha256": sha256_file(path),
            "python_type": f"{type(model).__module__}.{type(model).__name__}",
            "features": (
                list(getattr(model, "feature_names_in_"))
                if getattr(model, "feature_names_in_", None) is not None
                else []
            ),
        }
    )

output = ROOT / "artifacts/inventory.json"
output.write_text(json.dumps(inventory, ensure_ascii=False, indent=2), encoding="utf-8")
print(output)
