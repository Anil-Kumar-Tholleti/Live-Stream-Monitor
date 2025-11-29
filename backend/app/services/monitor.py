from __future__ import annotations

import asyncio
import logging
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional, Set
from uuid import uuid4

from ..core.config import settings
from ..schemas import RecordCreate
from .ffmpeg import FFmpegStreamer
from .latency import LatencyTracker
from .storage import StorageService
from .summarizer import SummarizationService
from .transcription import TranscriptionService
from .websocket import ConnectionManager

logger = logging.getLogger(__name__)
FILENAME_PATTERN = re.compile(r"chunk_(\d{8})_(\d{6})")


class MonitorController:
    def __init__(
        self,
        storage: StorageService,
        ws_manager: ConnectionManager,
        latency_tracker: LatencyTracker,
        transcriber: TranscriptionService | None = None,
        summarizer: SummarizationService | None = None,
        ffmpeg_streamer: FFmpegStreamer | None = None,
    ) -> None:
        self.storage = storage
        self.ws_manager = ws_manager
        self.latency_tracker = latency_tracker
        self.session_id: Optional[str] = None
        self._ffmpeg = ffmpeg_streamer or FFmpegStreamer()
        self._transcriber = transcriber or TranscriptionService()
        self._summarizer = summarizer or SummarizationService()
        self._stop_event = asyncio.Event()
        self._processor_task: Optional[asyncio.Task] = None
        self.current_chunk: Optional[str] = None
        self._processed_files: Set[str] = set()
        self.running = False

    async def start(self) -> str:
        if self.running:
            logger.info("Monitor already running")
            return self.session_id or ""
        self.session_id = uuid4().hex
        self._stop_event = asyncio.Event()
        self._processed_files = set()
        await self._ffmpeg.start()
        self._processor_task = asyncio.create_task(self._process_loop())
        self.running = True
        logger.info("Monitoring started (session %s)", self.session_id)
        return self.session_id

    async def stop(self) -> None:
        if not self.running:
            return
        self._stop_event.set()
        await self._ffmpeg.stop()
        if self._processor_task:
            await self._processor_task
        self.running = False
        self.current_chunk = None
        logger.info("Monitoring stopped")

    async def _process_loop(self) -> None:
        try:
            while not self._stop_event.is_set():
                await self._scan_for_chunks()
                await asyncio.sleep(2)
        except asyncio.CancelledError:  # pragma: no cover
            logger.info("Processor task cancelled")
        except Exception as exc:  # pragma: no cover
            logger.exception("Processor loop failure: %s", exc)

    async def _scan_for_chunks(self) -> None:
        chunk_dir = settings.chunk_dir
        chunk_dir.mkdir(parents=True, exist_ok=True)
        files = sorted(chunk_dir.glob(f"*.{settings.chunk_format}"))
        for file_path in files:
            if file_path.name in self._processed_files:
                continue
            if not self._file_ready(file_path):
                continue
            await self._handle_chunk(file_path)
            self._processed_files.add(file_path.name)

    def _file_ready(self, path: Path) -> bool:
        if path.stat().st_size == 0:
            return False
        age = datetime.now(tz=timezone.utc) - datetime.fromtimestamp(
            path.stat().st_mtime, tz=timezone.utc
        )
        return age.total_seconds() > 1

    async def _handle_chunk(self, audio_path: Path) -> None:
        try:
            video_start, video_end = self._parse_times(audio_path.name)
        except ValueError as exc:
            logger.warning("Skipping chunk %s: %s", audio_path.name, exc)
            return
        self.current_chunk = audio_path.name
        logger.info("Processing chunk %s", audio_path.name)

        transcription = await self._transcriber.transcribe(audio_path)
        summary = await self._summarizer.summarize(transcription.text)

        payload = RecordCreate(
            session_id=self.session_id or "",
            timestamp=video_end.isoformat(),
            video_start=video_start.time().isoformat(timespec="seconds"),
            video_end=video_end.time().isoformat(timespec="seconds"),
            audio_path=str(audio_path),
            transcript=transcription.text,
            summary=summary.text,
            transcript_ms=transcription.latency_ms,
            summary_ms=summary.latency_ms,
        )

        record = self.storage.create_record(payload)
        self.latency_tracker.add(transcription.latency_ms, summary.latency_ms)
        message = {
            "id": record.id,
            "timestamp": record.timestamp,
            "video_start": record.video_start,
            "video_end": record.video_end,
            "transcript": record.transcript,
            "summary": record.summary,
            "latency_ms": {
                "transcript_ms": record.transcript_ms,
                "summary_ms": record.summary_ms,
            },
        }
        await self.ws_manager.broadcast(message)
        self.current_chunk = None
        logger.info(
            "Chunk %s processed (transcript %sms, summary %sms)",
            audio_path.name,
            record.transcript_ms,
            record.summary_ms,
        )

    def _parse_times(self, filename: str) -> tuple[datetime, datetime]:
        match = FILENAME_PATTERN.search(filename)
        if not match:
            raise ValueError("invalid filename format")
        date_part, time_part = match.groups()
        start = datetime.strptime(f"{date_part}{time_part}", "%Y%m%d%H%M%S").replace(
            tzinfo=timezone.utc
        )
        end = start + timedelta(seconds=settings.chunk_length_seconds)
        return start, end

    def status(self) -> dict:
        return {
            "running": self.running,
            "session_id": self.session_id,
            "current_chunk": self.current_chunk,
            "latencies": self.latency_tracker.averages,
        }

