"""Run the extractor on real generated audio files, without mocking Mutagen."""

import shutil
import subprocess
from pathlib import Path

import pytest

from media_meta import extract_metadata


def _make_audio(path: Path, *options: str) -> Path:
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        pytest.skip("ffmpeg unavailable")
    subprocess.run(
        [ffmpeg, "-v", "error", "-f", "lavfi", "-i", "sine=duration=1", *options, str(path)],
        check=True,
    )
    return path


@pytest.mark.parametrize("extension", ["mp3", "m4a", "flac", "opus"])
def test_embedded_date_is_read(tmp_path: Path, extension: str):
    path = _make_audio(tmp_path / f"a.{extension}", "-metadata", "date=2024-05-10T14:22:00")

    metadata = extract_metadata(path)

    assert "error" not in metadata
    assert metadata["recorded_on"] == "2024-05-10T14:22:00"
    assert metadata["recorded_on_observation"]["timezone_status"] == "naive"
    assert metadata["duration_seconds"] == pytest.approx(1, abs=0.1)


@pytest.mark.parametrize("extension", ["wav", "aiff", "flac"])
def test_file_without_a_date_still_reports_technical_metadata(tmp_path: Path, extension: str):
    path = _make_audio(tmp_path / f"a.{extension}")

    metadata = extract_metadata(path)

    assert "error" not in metadata
    assert metadata["recorded_on"] is None
    assert metadata["filesystem_time_candidate"]["confidence"] == "low"
    assert metadata["duration_seconds"] == pytest.approx(1, abs=0.1)
    assert metadata["sample_rate_hz"] == 44100


def test_unrecognized_file_is_reported(tmp_path: Path):
    path = tmp_path / "notes.txt"
    path.write_text("not audio")

    assert extract_metadata(path)["error"] == "Not a recognized media format"
