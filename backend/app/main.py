from __future__ import annotations

import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from .core import config  # noqa: F401 ensures settings import
from .core.config import settings
from .core.logging import configure_logging  # noqa: F401
from .database import SessionLocal, init_db
from .routers import control, metrics, records
from .services.latency import LatencyTracker
from .services.monitor import MonitorController
from .services.storage import StorageService
from .services.websocket import ConnectionManager

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    frontend_dir = Path(__file__).resolve().parents[2] / "frontend"
    static_dir = frontend_dir / "static"
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/", response_class=HTMLResponse)
    async def index(_: Request):
        return HTMLResponse((frontend_dir / "index.html").read_text(encoding="utf-8"))

    app.include_router(control.router)
    app.include_router(records.router)
    app.include_router(metrics.router)

    @app.on_event("startup")
    async def startup_event():
        init_db()
        storage = StorageService(SessionLocal)
        ws_manager = ConnectionManager()
        latency_tracker = LatencyTracker()
        monitor = MonitorController(
            storage=storage,
            ws_manager=ws_manager,
            latency_tracker=latency_tracker,
        )
        app.state.storage = storage
        app.state.ws_manager = ws_manager
        app.state.latency_tracker = latency_tracker
        app.state.monitor = monitor
        logger.info("Application started")

    return app


app = create_app()

