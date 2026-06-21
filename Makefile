.PHONY: install-backend install-frontend dev-backend dev-frontend test build up down register-models inventory

install-backend:
	python -m pip install -e packages/dss_core -e 'apps/backend[dev]'

install-frontend:
	cd apps/frontend && npm install

dev-backend:
	cd apps/backend && PROJECT_ROOT=../.. SERVING_MODE=local uvicorn app.main:app --reload --port 8000

dev-frontend:
	cd apps/frontend && npm run dev

test:
	PYTHONPATH=packages/dss_core:apps/backend pytest -q -m "not slow" apps/backend/tests tests

test-smoke:
	PYTHONPATH=packages/dss_core:apps/backend pytest -q -m slow tests/test_inference_smoke.py

build:
	cd apps/frontend && npm run build

up:
	docker compose up --build

down:
	docker compose down

register-models:
	python ml/register_models.py

inventory:
	python scripts/artifact_inventory.py
