from __future__ import annotations

from fastapi import APIRouter, Request

from ..schemas import MetricsResponse

router = APIRouter()


@router.get("/metrics", response_model=MetricsResponse)
async def metrics(request: Request):
    tracker = request.app.state.latency_tracker
    storage = request.app.state.storage
    averages = tracker.averages
    return MetricsResponse(
        average_transcript_ms=averages["transcript_ms"],
        average_summary_ms=averages["summary_ms"],
        recent=tracker.recent,
        total_records=storage.count_records(),
    )

