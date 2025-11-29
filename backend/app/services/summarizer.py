from __future__ import annotations

import asyncio
import logging
import re
import time
from dataclasses import dataclass

try:
    from openai import AsyncOpenAI
except ImportError:  # pragma: no cover
    AsyncOpenAI = None  # type: ignore

from ..core.config import settings

logger = logging.getLogger(__name__)


SUMMARY_PROMPT = (
    "Summarize this one-minute FOX Live Now transcript in 15 words or fewer. "
    "Do not add new facts. Respond with plain text only."
)


@dataclass
class SummaryResult:
    text: str
    latency_ms: int


def truncate_summary(summary: str, max_words: int = 15) -> str:
    words = re.findall(r"\b[\w'-]+\b", summary)
    if len(words) <= max_words:
        return summary.strip()
    truncated = " ".join(words[:max_words])
    return truncated.strip()


class SummarizationService:
    def __init__(self) -> None:
        self.provider = settings.llm_provider
        self.client = None
        if self.provider == "openai":
            if not settings.openai_api_key:
                logger.warning("OPENAI_API_KEY missing; falling back to mock summaries")
                self.provider = "mock"
            elif not AsyncOpenAI:
                raise ImportError("openai package not installed")
            else:
                self.client = AsyncOpenAI(api_key=settings.openai_api_key)

    async def summarize(self, transcript: str) -> SummaryResult:
        start = time.perf_counter()
        if self.provider == "mock":
            text = truncate_summary(f"Mock summary for: {transcript}", 15)
            latency_ms = int((time.perf_counter() - start) * 1000)
            return SummaryResult(text=text, latency_ms=latency_ms)

        if self.provider == "local":
            logger.warning("Local LLM not implemented; returning heuristic summary.")
            await asyncio.sleep(0.05)
            text = truncate_summary(transcript.split(".")[0], 15)
            latency_ms = int((time.perf_counter() - start) * 1000)
            return SummaryResult(text=text, latency_ms=latency_ms)

        return await self._summarize_openai(transcript, start)

    async def _summarize_openai(self, transcript: str, start: float) -> SummaryResult:
        attempt = 0
        last_exc: Exception | None = None
        while attempt < settings.retry_attempts:
            attempt += 1
            try:
                assert self.client is not None
                response = await self.client.chat.completions.create(
                    model=settings.openai_chat_model,
                    messages=[
                        {
                            "role": "system",
                            "content": SUMMARY_PROMPT,
                        },
                        {
                            "role": "user",
                            "content": transcript,
                        },
                    ],
                )
                content = response.choices[0].message.content  # type: ignore[attr-defined]
                if not content:
                    raise ValueError("Empty response from OpenAI")
                text = content.strip()
                if len(text.split()) > 15 and attempt < 2:
                    logger.info("Summary too long (%s words); re-prompting", len(text.split()))
                    continue
                latency_ms = int((time.perf_counter() - start) * 1000)
                final_text = truncate_summary(text, 15)
                logger.info("LLM summary complete in %sms", latency_ms)
                return SummaryResult(text=final_text, latency_ms=latency_ms)
            except Exception as exc:  # pragma: no cover - network
                last_exc = exc
                logger.warning("LLM attempt %s failed: %s", attempt, exc)
                await asyncio.sleep(settings.retry_backoff_seconds)
        if last_exc:
            raise RuntimeError(f"Summarization failed: {last_exc}")
        raise RuntimeError("Summarization failed without exception")

