FROM python:3.11-slim
WORKDIR /app
COPY packages/dss_core /app/packages/dss_core
COPY services/cancellation-model /app/service
COPY artifacts/problem1 /app/artifacts/problem1
RUN pip install --no-cache-dir -e /app/packages/dss_core && pip install --no-cache-dir bentoml==1.4.39
WORKDIR /app/service
EXPOSE 3001
CMD ["bentoml", "serve", "service.py:CancellationService", "--host", "0.0.0.0", "--port", "3001"]
