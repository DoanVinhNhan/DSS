from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app

from app.api.v1.routes import router
from app.core.settings import get_settings
from app.infrastructure.audit import AuditRepository
from app.infrastructure.gateway import build_gateway

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.settings = settings
    app.state.gateway = build_gateway(settings).gateway
    app.state.audit = AuditRepository(settings.audit_path)
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="API điều phối dự đoán hủy phòng, dự báo công suất và khuyến nghị DSS.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(router, prefix=settings.api_prefix)
app.mount("/metrics", make_asgi_app())


@app.get("/")
async def root() -> dict[str, str]:
    return {"service": settings.app_name, "docs": "/docs", "health": f"{settings.api_prefix}/health"}
