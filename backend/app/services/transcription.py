from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass
from pathlib import Path

try:
    from openai import AsyncOpenAI
except ImportError:  # pragma: no cover
    AsyncOpenAI = None  # type: ignore

from ..core.config import settings

logger = logging.getLogger(__name__)


@dataclass
class TranscriptionResult:
    text: str
    latency_ms: int
    confidence: float | None = None


class TranscriptionService:
    def __init__(self) -> None:
        self.provider = settings.stt_provider
        self.client = None
        if self.provider == "openai":
            if not settings.openai_api_key:
                logger.warning("OPENAI_API_KEY missing; falling back to mock STT")
                self.provider = "mock"
            elif not AsyncOpenAI:
                raise ImportError("openai package not installed")
            else:
                self.client = AsyncOpenAI(api_key=settings.openai_api_key)

    async def transcribe(self, audio_path: Path) -> TranscriptionResult:
        start = time.perf_counter()
        if self.provider == "mock":
            text = f"[mock transcript for {audio_path.name}]"
            latency_ms = int((time.perf_counter() - start) * 1000)
            return TranscriptionResult(text=text, latency_ms=latency_ms, confidence=1.0)

        if self.provider == "local":
            logger.warning("Local STT not implemented; defaulting to mock result.")
            await asyncio.sleep(0.1)
            latency_ms = int((time.perf_counter() - start) * 1000)
            return TranscriptionResult(
                text=f"[local transcript placeholder {audio_path.name}]",
                latency_ms=latency_ms,
                confidence=0.8,
            )

        return await self._transcribe_openai(audio_path, start)

    async def _transcribe_openai(self, audio_path: Path, start: float) -> TranscriptionResult:
        attempt = 0
        last_exc: Exception | None = None
        while attempt < settings.retry_attempts:
            attempt += 1
            try:
                assert self.client is not None
                with open(audio_path, "rb") as audio_file:
                    response = await self.client.audio.transcriptions.create(
                        model=settings.openai_whisper_model,
                        file=audio_file,
                        response_format="verbose_json",
                    )
                latency_ms = int((time.perf_counter() - start) * 1000)
                text = response.text.strip()
                confidence = getattr(response, "confidence", None)
                logger.info("STT complete in %sms", latency_ms)
                return TranscriptionResult(text=text, latency_ms=latency_ms, confidence=confidence)
            except Exception as exc:  # pragma: no cover - network
                last_exc = exc
                logger.warning("STT attempt %s failed: %s", attempt, exc)
                await asyncio.sleep(settings.retry_backoff_seconds)
        raise RuntimeError(f"Transcription failed after {settings.retry_attempts} attempts: {last_exc}")

