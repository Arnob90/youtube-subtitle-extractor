# Sub-Extractor Implementation Plan

## Overview

Implement a CLI script that downloads YouTube subtitles in json3 format and converts them to plaintext. The prototype logic already exists in `sub_extractor.py`; the task is to wire it into the package entry point (`sub_extractor.main:main`) using `yt-dlp` for the download step.

## Requirements

1. **Dependencies** (already declared in `pyproject.toml`):
   - `yt-dlp>=2026.10.26` — used to fetch subtitles from YouTube URLs
   - Python `>=3.14` (per `.python-version` and `pyproject.toml`)

2. **No new dependencies needed** — `yt-dlp` is already listed. If additional JSON parsing or CLI argument handling is needed, the standard library (`json`, `argparse`) suffices.

## Files to Modify

| File | Change |
|------|--------|
| `src/sub_extractor/main.py` | Replace the stub with the real CLI entry point |
| `src/sub_extractor/__init__.py` | Optionally update the placeholder message |

## Implementation Steps

### Step 1: Implement `main()` in `src/sub_extractor/main.py`

The function should:

1. Accept a YouTube URL as a command-line argument (use `argparse`).
2. Use `yt-dlp`'s Python API (`yt_dlp.YoutubeDL`) to download subtitles in json3 format:
   - Set `writesubs = True`
   - Set `subtitlesformat = "json3"`
   - Set `writeautomaticsub = True` to capture auto-generated subtitles
   - Use `skip_download = True` to avoid downloading the video itself
   - Configure a temp output template so the json3 file is written to a known location
3. Locate the downloaded `.json3` file.
4. Read and parse the json3 file (same logic as the prototype in `sub_extractor.py`):
   - Iterate over `events`
   - For each event with `segs`, extract `utf8` text from each segment
   - Replace newlines with spaces
   - Join and normalize whitespace
5. Print the resulting plaintext to stdout.

### Step 2: Update `src/sub_extractor/__init__.py` (optional)

Update the placeholder `main` function or remove it if not needed. The entry point in `pyproject.toml` points to `sub_extractor.main:main`, so `__init__.py` is not strictly required for the CLI to work.

### Step 3: Test the implementation

1. Install the package in editable mode:
   ```bash
   uv pip install -e .
   ```
2. Run with a sample YouTube URL:
   ```bash
   sub-extractor "https://www.youtube.com/watch?v=EXAMPLE"
   ```
3. Verify that plaintext output is produced.

## Edge Cases to Handle

- **No subtitles available**: `yt-dlp` may fail or produce no json3 file. Handle `FileNotFoundError` or check for the file's existence before parsing.
- **Auto-generated vs. manual subtitles**: Use `writeautomaticsub = True` to fall back to auto-generated captions when manual ones aren't available.
- **Multiple languages**: Optionally accept a `--lang` argument (default `"en"`) and set `subtitleslangs` in the `YoutubeDL` options.
- **Network errors**: Wrap the `yt-dlp` call in a try/except to catch `yt_dlp.utils.YoutubeDLError` and report a clean error message.
- **Empty json3 file**: If the downloaded file has no events or segments, output an empty string or a warning.

## Verification

- Run `sub-extractor` with a known YouTube video URL that has captions.
- Confirm the output is clean plaintext with no JSON artifacts or embedded newlines.
- Confirm the script exits with a non-zero code and a helpful message when given an invalid URL or a video without subtitles.

## Commands to Run (for implementation/testing)

```bash
# Install dependencies
uv sync

# Install the package in editable mode
uv pip install -e .

# Test
sub-extractor "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```