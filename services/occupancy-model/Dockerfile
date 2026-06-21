FROM python:3.11-slim
WORKDIR /app
COPY packages/dss_core /app/packages/dss_core
COPY services/occupancy-model /app/service
COPY artifacts/problem2 /app/artifacts/problem2
COPY data/raw/problem2 /app/data/raw/problem2
COPY data/validation/problem2 /app/data/validation/problem2
RUN pip install --no-cache-dir -e /app/packages/dss_core && pip install --no-cache-dir bentoml==1.4.39 holidays>=0.80
WORKDIR /app/service
EXPOSE 3002
CMD ["bentoml", "serve", "service.py:OccupancyService", "--host", "0.0.0.0", "--port", "3002"]
