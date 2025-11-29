import shutil
import subprocess

import pytest

from backend.app.core.config import settings
from backend.app.services.ffmpeg import build_segment_command


def test_build_segment_command(temp_chunk_dir):
    cmd = build_segment_command(
        input_url="test_input",
        output_dir=temp_chunk_dir,
        chunk_seconds=60,
        sample_rate=16000,
        channels=1,
        fmt="wav",
    )
    assert cmd[0].endswith("ffmpeg")
    assert "-segment_time" in cmd
    assert str(temp_chunk_dir) in cmd[-1]


@pytest.mark.integration
def test_ffmpeg_segmentation_runs(tmp_path, sample_audio_file):
    if shutil.which("ffmpeg") is None:
        pytest.skip("ffmpeg not installed")
    output_dir = tmp_path / "chunks"
    cmd = build_segment_command(
        input_url=str(sample_audio_file),
        output_dir=output_dir,
        chunk_seconds=1,
        sample_rate=settings.sample_rate,
        channels=settings.channels,
        fmt="wav",
    )
    result = subprocess.run(cmd, capture_output=True)
    assert result.returncode == 0
    files = list(output_dir.glob("*.wav"))
    assert files, "expected ffmpeg to output segments"

