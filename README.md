# youtube-subtitle-extractor

Download YouTube subtitles and print them as plain text.

`youtube-subtitle-extractor` uses [yt-dlp](https://github.com/yt-dlp/yt-dlp) to fetch a
video's captions in JSON3 format (`json3`), then converts that structured
subtitle data into clean, normalized plaintext suitable for piping into other
tools, transcripts, or summarizers.

## Features

- Downloads **manual** or **auto-generated** captions (falls back to
  auto-generated when no manual subtitles exist).
- Outputs a single block of whitespace-normalized plaintext to stdout — no
  JSON artifacts, no embedded newlines.
- Supports language selection via `--lang`.
- Never downloads the video itself (`skip_download`); only the subtitle track
  is fetched.
- Runs in a temporary directory that is cleaned up automatically.

## Installation

```bash
uv sync
uv pip install -e .
```

This installs the `youtube-subtitle-extractor` console script into the active environment.

## Usage

```bash
youtube-subtitle-extractor "https://www.youtube.com/watch?v=VIDEO_ID"
```

### Options

| Option | Description | Default |
|--------|-------------|---------|
| `url` | YouTube video URL (positional, required) | — |
| `--lang` | Subtitle language code (e.g. `en`, `es`, `ja`) | `en` |

### Examples

```bash
# Default English subtitles
youtube-subtitle-extractor "https://www.youtube.com/watch?v=dQw4w9WgXcQ"


# Write it to a file
youtube-subtitle-extractor "https://www.youtube.com/watch?v=dQw4w9WgXcQ" > extracted.txt

# Spanish auto-generated captions
youtube-subtitle-extractor --lang es "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# Pipe the transcript into another tool
youtube-subtitle-extractor "https://www.youtube.com/watch?v=..." | wc -w
```

## How it works

1. `main()` parses the URL and optional `--lang` via `argparse`.
2. A `yt_dlp.YoutubeDL` instance is configured with:
   - `skip_download=True` — fetch subtitles only, not the video.
   - `writesubs=True`, `writeautomaticsub=True` — download manual captions,
     falling back to auto-generated ones.
   - `subtitlesformat="json3"` — request the JSON3 subtitle format.
   - `subtitleslangs=[lang]` — the requested language code.
   - `outtmpl` pointing at a `tempfile.TemporaryDirectory` so the `.json3`
     file is written to a scratch location and cleaned up afterwards.
3. `yt-dlp` downloads the subtitle track. Any `YoutubeDLError` (bad URL,
   network failure, unavailable video) is caught and reported to stderr with
   exit code 1.
4. If no `.json3` file was produced (e.g. the video has no captions in the
   requested language), the program prints an error and exits 1.
5. `parse_json3_to_text()` reads the JSON3 file and extracts plaintext:
   - Iterates over the top-level `events` list.
   - For each event containing `segs`, collects the `utf8` text of every
     segment, replacing internal newlines with spaces.
   - Joins all segments and normalizes whitespace via `" ".join(
     "".join(segments).split())`.
6. The resulting plaintext is printed to stdout.

## Code documentation

### `src/youtube_subtitle_extractor/main.py`

#### `parse_json3_to_text(json3_path: pathlib.Path) -> str`

Reads a JSON3 subtitle file and returns normalized plaintext.

- **Parameters:** `json3_path` — path to the `.json3` file produced by
  yt-dlp.
- **Returns:** a single string of whitespace-normalized text.
- **Algorithm:** mirrors the logic of the original prototype
  (`examples/prototype.py`): collect `utf8` text from every segment in every
  event, replace newlines with spaces, then collapse all whitespace.

#### `main() -> None`

The CLI entry point (registered as `youtube-subtitle-extractor` in `pyproject.toml`).

- Parses command-line arguments (`url`, `--lang`).
- Configures and runs `yt_dlp.YoutubeDL` inside a
  `tempfile.TemporaryDirectory` context manager, so the downloaded `.json3`
  file is always cleaned up — even on error paths that exit the process.
- Handles `YoutubeDLError` and the missing-subtitle-file case with clean
  error messages to stderr and non-zero exit codes.
- Prints the final plaintext to stdout.

### `src/youtube_subtitle_extractor/__init__.py`

Package marker exposing `__version__`.

## Requirements

- Python >= 3.14
- `yt-dlp` (declared in `pyproject.toml`)

## Author

Arnob90 (<arnob8066@gmail.com>) — see `pyproject.toml`.
