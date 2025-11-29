import math
import os
import struct
import wave
from pathlib import Path

import pytest


@pytest.fixture(scope="session", autouse=True)
def configure_env():
    os.environ.setdefault("STT_PROVIDER", "mock")
    os.environ.setdefault("LLM_PROVIDER", "mock")
    os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
    yield


@pytest.fixture
def temp_chunk_dir(tmp_path, monkeypatch):
    chunk_dir = tmp_path / "chunks"
    chunk_dir.mkdir()
    monkeypatch.setenv("CHUNK_DIR", str(chunk_dir))
    return chunk_dir


@pytest.fixture
def sample_audio_file(tmp_path) -> Path:
    """Generate a short sine wave wav file for ffmpeg tests."""
    audio_path = tmp_path / "sample.wav"
    framerate = 16000
    duration = 2
    frequency = 440
    amplitude = 16000
    with wave.open(str(audio_path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(framerate)
        for i in range(duration * framerate):
            value = int(amplitude * math.sin(2 * math.pi * frequency * (i / framerate)))
            wf.writeframes(struct.pack("<h", value))
    return audio_path

