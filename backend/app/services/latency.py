from __future__ import annotations

from collections import deque
from statistics import mean
from typing import Deque, Dict, List

from ..core.config import settings


class LatencyTracker:
    def __init__(self, window: int | None = None) -> None:
        self.window = window or settings.metrics_window
        self._recent: Deque[Dict[str, int]] = deque(maxlen=self.window)

    def add(self, transcript_ms: int, summary_ms: int) -> None:
        self._recent.append(
            {"transcript_ms": transcript_ms, "summary_ms": summary_ms}
        )

    @property
    def recent(self) -> List[Dict[str, int]]:
        return list(self._recent)

    @property
    def averages(self) -> Dict[str, float]:
        if not self._recent:
            return {"transcript_ms": 0.0, "summary_ms": 0.0}
        return {
            "transcript_ms": mean(item["transcript_ms"] for item in self._recent),
            "summary_ms": mean(item["summary_ms"] for item in self._recent),
        }

