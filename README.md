# Media Meta

A small Python library and command-line tool that reads technical details from an audio or video file and reports when it was probably recorded, along with the evidence for that date.

```console
$ media-meta interview.m4a
{
    "filename": "interview.m4a",
    "recorded_on": "2024-05-10T14:22:00",
    "recorded_on_source": "tag",
    "recorded_on_observation": {
        "tag_key": "©day",
        "raw_value": "2024-05-10T14:22:00",
        "timezone_status": "naive",
        "date_precision": "second",
        "confidence": "medium",
        ...
    },
    "duration_seconds": 1.0448979591836736,
    "format": "MP4",
    ...
}
```

Here the file carries a date and time but no timezone, so the result says `naive` instead of assuming one. The output is shortened; the real command prints every field.

## The problem

Recording dates in media files are unreliable. Some files hold only a year, many leave out the timezone, and many have no date at all. A common shortcut is to fall back to the file's own timestamp, but copying or downloading a file can change that, and the result looks just as trustworthy as a real recording date.

## What it does

- Keeps every date tag it finds, with the tag name, original text, precision (year, month, day, minute, or second), and timezone status.
- Leaves `recorded_on` empty when no embedded date can be read. The file's timestamp is reported separately, as a low-confidence `filesystem_time_candidate`.
- Reports duration, format, sample rate, channels, and bitrate where the format provides them.
- For clips cut from a longer MP4 or M4A recording, stores and reads back where the clip came from (`SegmentProvenance`). Each write goes to a temporary copy and is checked before it replaces the original.

Tags are read with [Mutagen](https://mutagen.readthedocs.io/).

## How it differs from ExifTool, MediaInfo, and ffprobe

Those tools read far more formats and print the tags they find. Working out which tag is the recording date, how precise it is, and whether its timezone is known is left to you. Media Meta does that one step. It gives a single answer with the evidence behind it, or says it doesn't know, so a program sorting hundreds of recordings doesn't mistake a download date for a recording date.

If you want every tag in a file, use ExifTool.

## Install

With [uv](https://docs.astral.sh/uv/), as a command:

```bash
uv tool install git+https://github.com/GoWithitRoger/media-meta.git
```

Or as a library in a uv project:

```bash
uv add git+https://github.com/GoWithitRoger/media-meta.git
```

```python
from media_meta import extract_metadata

metadata = extract_metadata("interview.m4a")
print(metadata["recorded_on"], metadata["recorded_on_source"])
```

## Limits

- Dates are read from ID3 tags (MP3), MP4/M4A tags, and Vorbis comments (FLAC, Ogg, Opus). Dates stored in WAV `INFO` or Broadcast WAV chunks, and the creation time in MP4 and QuickTime file headers, are not read yet.
- A date tag can hold a release date instead of a recording date. Check `tag_key` before relying on it.
- Re-encoding or remuxing a clip can remove its `SegmentProvenance`, so write it last.

## Development

```bash
git clone https://github.com/GoWithitRoger/media-meta.git
cd media-meta
uv sync --all-extras --locked
uv run ruff check .
uv run ty check
uv run pytest
```

Some tests generate short audio files with `ffmpeg` and are skipped if it is not installed.

## About

I built this as a helper for my own audio projects. I decided how it should treat uncertain dates and directed AI coding agents to write the code and tests.

## License

MIT. See [LICENSE](LICENSE).
