from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.database import Base
from backend.app.services.latency import LatencyTracker
from backend.app.services.monitor import MonitorController
from backend.app.services.storage import StorageService
from backend.app.services.summarizer import SummaryResult
from backend.app.services.transcription import TranscriptionResult


class StubTranscriber:
    async def transcribe(self, audio_path: Path) -> TranscriptionResult:
        return TranscriptionResult(text=f"Transcript for {audio_path.name}", latency_ms=1200, confidence=0.9)


class StubSummarizer:
    async def summarize(self, transcript: str) -> SummaryResult:
        return SummaryResult(text="Stub summary within fifteen words only", latency_ms=400)


class StubWebsocketManager:
    def __init__(self):
        self.messages = []

    async def broadcast(self, message):
        self.messages.append(message)


class StubFFmpeg:
    async def start(self):
        return None

    async def stop(self):
        return None


@pytest.mark.asyncio
async def test_monitor_handles_chunk(tmp_path, sample_audio_file):
    db_path = tmp_path / "test.db"
    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    Session = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    Base.metadata.create_all(bind=engine)
    storage = StorageService(Session)
    ws_manager = StubWebsocketManager()
    latency_tracker = LatencyTracker(window=5)

    monitor = MonitorController(
        storage=storage,
        ws_manager=ws_manager,
        latency_tracker=latency_tracker,
        transcriber=StubTranscriber(),
        summarizer=StubSummarizer(),
        ffmpeg_streamer=StubFFmpeg(),
    )
    monitor.session_id = "test-session"

    chunk_file = tmp_path / "chunk_20250101_120000.wav"
    chunk_file.write_bytes(sample_audio_file.read_bytes())

    await monitor._handle_chunk(chunk_file)

    records = storage.list_records()
    assert len(records) == 1
    assert len(records[0].summary.split()) <= 15
    assert ws_manager.messages, "expected websocket broadcast"
    assert latency_tracker.recent

