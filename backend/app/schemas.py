from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, validator


class RecordBase(BaseModel):
    id: int
    session_id: str
    timestamp: str
    video_start: str
    video_end: str
    audio_path: str
    transcript: str
    summary: str
    transcript_ms: int
    summary_ms: int
    created_at: datetime

    class Config:
        orm_mode = True


class RecordResponse(RecordBase):
    latency_ms: Dict[str, int] = Field(
        default_factory=lambda: {"transcript_ms": 0, "summary_ms": 0}
    )

    @validator("latency_ms", pre=True, always=True)
    def attach_latency(cls, value: Dict[str, int], values: Dict[str, Any]) -> Dict[str, int]:
        if value:
            return value
        return {
            "transcript_ms": values.get("transcript_ms", 0),
            "summary_ms": values.get("summary_ms", 0),
        }


class StartResponse(BaseModel):
    session_id: str
    stream_start_time: datetime
    status: str


class StopResponse(BaseModel):
    status: str
    stopped_at: datetime


class StatusResponse(BaseModel):
    running: bool
    session_id: Optional[str]
    current_chunk: Optional[str]
    latencies: Dict[str, float]


class MetricsResponse(BaseModel):
    average_transcript_ms: float
    average_summary_ms: float
    recent: List[Dict[str, int]]
    total_records: int


class RecordCreate(BaseModel):
    session_id: str
    timestamp: str
    video_start: str
    video_end: str
    audio_path: str
    transcript: str
    summary: str
    transcript_ms: int
    summary_ms: int

