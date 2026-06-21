# Báo cáo triển khai mã nguồn Hotel DSS Web Platform

## Phạm vi đã triển khai

Mã nguồn được tổ chức thành bốn khối độc lập:

1. `data/`: dữ liệu gốc, dữ liệu kiểm định, file mẫu và contract đầu vào.
2. `artifacts/` + `ml/`: model hiện có, metadata, inventory và script đăng ký MLflow.
3. `apps/backend/` + `services/`: FastAPI orchestration, audit log và hai BentoML model service.
4. `apps/frontend/`: Next.js/React dashboard dùng Material UI, TanStack Query và ECharts.

## Chức năng đã hoàn thành

- Dự đoán xác suất hủy từ dữ liệu booking nghiệp vụ.
- Tự động tạo đủ 33 đặc trưng mà pipeline Stacking yêu cầu.
- Dự báo công suất bằng SARIMA cho khoảng thời gian tùy chọn.
- Hỗ trợ LightGBM và XGBoost ở trạng thái thử nghiệm.
- Kết hợp xác suất hủy và công suất theo ma trận quyết định 4×4.
- Trả model version, SHA-256 artifact, threshold và policy version trong response.
- API batch JSON và batch CSV cho bài toán hủy phòng.
- Audit log local bằng SQLite.
- OpenAPI schema và TypeScript type được sinh tự động.
- MLflow Tracking/Registry, PostgreSQL, MinIO, Prometheus và Grafana trong Docker Compose.
- Hai BentoML service độc lập cho bài toán 1 và bài toán 2.

## Kiểm tra đã thực hiện

- Python unit tests: `2 passed`, các smoke test model lớn được tách bằng marker `slow`.
- Frontend production build: thành công với Next.js `16.2.9`.
- OpenAPI TypeScript generation: thành công.
- Uvicorn local mode:
  - `GET /api/v1/health`: 200.
  - `POST /api/v1/occupancy/forecast`: 200.
  - `POST /api/v1/cancellations/predict`: 200.
- Direct end-to-end core flow: cancellation → SARIMA → decision policy chạy thành công.

## Kết quả smoke test mẫu

Với booking City Hotel ngày 10/09/2017, lead time 90 ngày:

- Xác suất hủy: khoảng `0.7003`.
- Mức rủi ro: `high`.
- Công suất lớn nhất trong kỳ lưu trú: khoảng `86.1%` với capacity 450.
- Khuyến nghị: yêu cầu đặt cọc, xác nhận thủ công và không overbooking.

## Hạn chế còn lại

- Docker không có sẵn trong môi trường xây dựng nên `docker compose up` chưa được chạy trực tiếp tại đây; cấu hình đã được tạo đầy đủ.
- MLflow và BentoML chưa được cài trong runtime xây dựng; service code đã được kiểm tra cú pháp, nhưng cần chạy Docker Compose để kiểm tra toàn bộ hạ tầng phân tán.
- Logic `is_holiday` gốc của LightGBM/XGBoost không được đóng gói trong artifact ban đầu; hai model này được đánh dấu `experimental`.
- Capacity 450 là cấu hình demo và phải được thay bằng sức chứa thực tế khi triển khai.
- `assigned_room_type` có thể chưa có tại thời điểm booking; hệ thống hỗ trợ fallback sang `reserved_room_type` và trả cảnh báo.

## Lệnh kiểm tra

```bash
make install-backend
make install-frontend
make test
make test-smoke
make build
```

## Lệnh chạy local

```bash
make dev-backend
make dev-frontend
```

## Lệnh chạy đầy đủ

```bash
make up
```
