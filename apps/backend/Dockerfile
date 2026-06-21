FROM python:3.11-slim
WORKDIR /app
COPY packages/dss_core /app/packages/dss_core
COPY apps/backend /app/backend
COPY configs /app/configs
COPY artifacts /app/artifacts
COPY data /app/data
RUN pip install --no-cache-dir -e /app/packages/dss_core && pip install --no-cache-dir -e /app/backend
WORKDIR /app/backend
ENV PROJECT_ROOT=/app
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
