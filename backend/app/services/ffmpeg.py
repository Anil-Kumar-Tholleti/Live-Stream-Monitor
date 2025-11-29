from __future__ import annotations

import asyncio
import logging
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List

from ..core.config import settings

logger = logging.getLogger(__name__)


def build_segment_command(
    input_url: str,
    output_dir: Path,
    chunk_seconds: int,
    sample_rate: int,
    channels: int,
    fmt: str,
) -> List[str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    pattern = str(output_dir / f"chunk_%Y%m%d_%H%M%S.{fmt}")
    return [
        settings.ffmpeg_binary,
        "-loglevel",
        "error",
        "-err_detect",
        "ignore_err",
        "-user_agent",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "-re",
        "-i",
        input_url,
        "-map",
        "0:a",
        "-f",
        "segment",
        "-segment_time",
        str(chunk_seconds),
        "-c:a",
        "pcm_s16le",
        "-ar",
        str(sample_rate),
        "-ac",
        str(channels),
        "-reset_timestamps",
        "1",
        "-segment_format",
        fmt,
        pattern,
    ]


class FFmpegStreamer:
    """Manage FFmpeg livestream segmentation within a subprocess."""

    def __init__(self, input_url: str | None = None) -> None:
        self.input_url = input_url or settings.ffmpeg_input_url
        self.process: asyncio.subprocess.Process | subprocess.Popen | None = None

    async def start(self) -> None:
        if self.process and getattr(self.process, "returncode", None) is None:
            logger.info("FFmpeg already running")
            return
        cmd = build_segment_command(
            input_url=self.input_url,
            output_dir=settings.chunk_dir,
            chunk_seconds=settings.chunk_length_seconds,
            sample_rate=settings.sample_rate,
            channels=settings.channels,
            fmt=settings.chunk_format,
        )
        
        # Find ffmpeg executable
        ffmpeg_path = shutil.which(settings.ffmpeg_binary)
        if not ffmpeg_path:
            raise FileNotFoundError(
                f"FFmpeg not found. Please install FFmpeg and ensure '{settings.ffmpeg_binary}' is in your PATH, "
                f"or set FFMPEG_BINARY environment variable to the full path."
            )
        
        # Replace the binary name with full path
        cmd[0] = ffmpeg_path
        logger.info("Launching FFmpeg: %s", " ".join(cmd))

        if sys.platform.startswith("win"):
            # On Windows, use shell=True to help with PATH resolution
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,  # type: ignore[attr-defined]
                shell=False,  # Use shell=False but with full path
            )
        else:
            self.process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

    async def stop(self) -> None:
        if not self.process:
            return

        if isinstance(self.process, subprocess.Popen):
            if self.process.poll() is None:
                self.process.terminate()
                try:
                    self.process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self.process.kill()
            logger.info("FFmpeg stopped with return code %s", self.process.returncode)
        else:
            if self.process.returncode is None:
                self.process.terminate()
                try:
                    await asyncio.wait_for(self.process.wait(), timeout=5)
                except asyncio.TimeoutError:
                    self.process.kill()
            logger.info("FFmpeg stopped with return code %s", self.process.returncode)

        self.process = None

