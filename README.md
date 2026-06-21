# Hotel DSS Web Platform

MVP web-based Decision Support System cho quản trị công suất phòng khách sạn.

## Kiến trúc

- **Frontend:** Next.js 16 + React 19 + Material UI + TanStack Query + ECharts.
- **Backend:** FastAPI, Pydantic, audit log SQLite ở local mode.
- **Model serving:** hai BentoML service độc lập cho bài toán hủy phòng và dự báo công suất.
- **MLOps:** MLflow Tracking/Model Registry, PostgreSQL và MinIO.
- **Monitoring:** Prometheus và Grafana.
- **Core package:** feature engineering, schema, inference và decision policy dùng chung.

## Artifact được tích hợp

- `artifacts/problem1/stacking_pipeline.pkl`: pipeline Stacking Classifier gồm preprocessing và mô hình.
- `artifacts/problem2/sarima.pkl`: mô hình SARIMA mặc định.
- `artifacts/problem2/lightgbm.pkl`, `xgboost.pkl`: mô hình dự báo thử nghiệm.
- Dữ liệu train/target và golden CSV nằm trong `data/`.

## Chạy nhanh không Docker

Yêu cầu Python 3.11–3.13 và Node.js 22.

```bash
make install-backend
make install-frontend
make test
make dev-backend
# terminal khác
make dev-frontend
```

Truy cập:

- Frontend: http://localhost:3000
- FastAPI docs: http://localhost:8000/docs

Backend mặc định chạy `SERVING_MODE=local`, tức dùng cùng domain/service code nhưng tải artifact trực tiếp. Chế độ này phục vụ phát triển và kiểm thử nhanh.

## Chạy đầy đủ bằng Docker Compose

```bash
make up
```

Các dịch vụ:

| Dịch vụ | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000/docs |
| Cancellation BentoML | http://localhost:3001 |
| Occupancy BentoML | http://localhost:3002 |
| MLflow | http://localhost:5000 |
| MinIO Console | http://localhost:9001 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3003 |

## Đăng ký model vào MLflow

Sau khi MLflow đã chạy:

```bash
python -m pip install mlflow==3.14.0
MLFLOW_TRACKING_URI=http://localhost:5000 PYTHONPATH=packages/dss_core python ml/register_models.py
```

Model được gắn alias `champion` trong Registry.

## Hợp đồng API

OpenAPI được xuất tại `docs/openapi.json`. TypeScript types được sinh bằng:

```bash
cd apps/frontend
npm run api:generate
```

## API chính

- `POST /api/v1/cancellations/predict`
- `POST /api/v1/cancellations/batch`
- `POST /api/v1/cancellations/batch-csv`
- `POST /api/v1/occupancy/forecast`
- `POST /api/v1/decisions/full-analysis`
- `GET /api/v1/models`
- `GET /api/v1/audit/recent`

## Lưu ý dữ liệu và mô hình

- Frontend gửi dữ liệu nghiệp vụ; server tự tạo đủ 33 feature của mô hình hủy phòng.
- `assigned_room_type` được tạm gán bằng `reserved_room_type` nếu chưa có và trả kèm cảnh báo.
- Dự báo LightGBM/XGBoost đang được đánh dấu `experimental` vì logic tạo `is_holiday` trong nguồn ban đầu không được đóng gói cùng model.
- Sức chứa 450 phòng là cấu hình demo, không phải kết luận về sức chứa thực tế của khách sạn.
