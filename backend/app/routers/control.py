from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request

from ..schemas import StartResponse, StatusResponse, StopResponse

router = APIRouter()


def get_monitor(request: Request):
    return request.app.state.monitor


@router.post("/start", response_model=StartResponse)
async def start_monitor(request: Request, monitor=Depends(get_monitor)):
    session_id = await monitor.start()
    return StartResponse(
        session_id=session_id,
        stream_start_time=datetime.now(tz=timezone.utc),
        status="running",
    )


@router.post("/stop", response_model=StopResponse)
async def stop_monitor(monitor=Depends(get_monitor)):
    await monitor.stop()
    return StopResponse(status="stopped", stopped_at=datetime.now(tz=timezone.utc))


@router.get("/status", response_model=StatusResponse)
async def status(monitor=Depends(get_monitor)):
    data = monitor.status()
    return StatusResponse(**data)


@router.get("/healthz")
async def healthcheck():
    return {"status": "ok"}

