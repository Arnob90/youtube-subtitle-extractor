# youtube-subtitle-extractor

Download YouTube subtitles in SRT format and convert them to clean plaintext.

`youtube-subtitle-extractor` uses [yt-dlp](https://github.com/yt-dlp/yt-dlp) to fetch
subtitles for one or more YouTube video or playlist URLs in `.srt` format, then
converts them into cleaned `.txt` files—removing cue numbers, timestamps, HTML
formatting tags, HTML entities, and consecutive duplicate lines commonly found
in YouTube auto-captions.

## Features

- Supports **manual** (`--write-subs`) and **auto-generated**
  (`--write-auto-subs`) subtitles, or both (manual with auto-sub fallback).
- Accepts one or more video or playlist URLs in a single run.
- Supports single or multiple language codes via `--lang` (e.g. `en`, `en,bn`,
  `all,-live_chat`).
- Automatically converts non-SRT subtitle formats (such as VTT) to `.srt` when
  `ffmpeg` is installed.
- Outputs cleaned `.txt` files (and keeps the `.srt` files by default, or
  deletes them with `--delete-srt`).
- Optionally joins all lines into a single paragraph (`--join`).
- Never downloads the video itself (`skip_download`); only subtitle tracks are
  fetched into a temporary directory before saving to the output directory.

## Installation

### From AUR (Arch Linux)

```bash
yay -S youtube-subtitle-extractor
```

### From source

```bash
uv sync
uv pip install -e .
```

This installs the `youtube-subtitle-extractor` console script into the active
environment.

## Usage

```bash
youtube-subtitle-extractor [OPTIONS] URL [URL ...]
```

### Options

| Option | Description | Default |
| -------- | ------------- | --------- |
| `urls` | One or more YouTube video or playlist URLs (positional, required) | — |
| `--write-subs`, `--write-sub` | Download manually uploaded subtitles | Enabled if neither flag is passed |
| `--write-auto-subs`, `--write-auto-sub` | Download auto-generated subtitles | Off |
| `--lang`, `--sub-langs` | Comma-separated subtitle language code(s) (e.g. `en`, `en,bn`, `all,-live_chat`) | `en` |
| `-o`, `--output-dir` | Directory to save the output files | `.` (current directory) |
| `--delete-srt` | Delete the `.srt` file(s) after converting to `.txt` | Off (keep `.srt`) |
| `--join` | Join all subtitle lines into a single paragraph instead of one line per cue | Off |
| `--no-playlist` | Download only the single video if the URL includes a playlist | Off |

### Examples

```bash
# Manual English subtitles (keeps both .srt and .txt)
youtube-subtitle-extractor --write-subs --lang en "https://www.youtube.com/watch?v=VIDEO_ID"

# Auto-generated English subtitles, single paragraph, delete .srt after converting
youtube-subtitle-extractor --write-auto-subs --lang en --join --delete-srt "https://www.youtube.com/watch?v=VIDEO_ID"

# Manual subs with auto-sub fallback, multiple languages, custom output directory
youtube-subtitle-extractor --write-subs --write-auto-subs --lang en,bn -o ./transcripts "URL1" "URL2"

# Single video only even if the URL contains a playlist parameter
youtube-subtitle-extractor --write-auto-subs --no-playlist "https://www.youtube.com/watch?v=VIDEO_ID&list=LIST_ID"
```

## How it works

1. `parse_args()` parses URLs and CLI options via `argparse`. If neither
   `--write-subs` nor `--write-auto-subs` is specified, it defaults to
   `--write-subs`.
2. A `yt_dlp.YoutubeDL` instance is configured inside a
   `tempfile.TemporaryDirectory` context manager with:
   - `skip_download=True` — fetch subtitles only, not the video.
   - `writesubtitles` / `writeautomaticsub` — set from `--write-subs` and
     `--write-auto-subs`.
   - `subtitleslangs` — parsed list of language codes from `--lang`.
   - `subtitlesformat="srt/vtt/best"` — prefer SRT directly, falling back to
     VTT or the best available format.
   - `noplaylist` — controlled by `--no-playlist`.
   - `FFmpegSubtitlesConvertor` postprocessor (`format="srt"`,
     `when="before_dl"`) when `ffmpeg` is found on `PATH`.
   - `outtmpl` pointing at the temporary directory so only subtitles fetched
     during the current run are processed and scratch files are cleaned up
     automatically.
3. If no `.srt` files were produced, the program reports an error to stderr
   (noting if non-SRT files were downloaded without `ffmpeg` installed) and
   exits with code 1.
4. `srt_to_plaintext()` parses each `.srt` file:
   - Reads the file with `utf-8-sig` encoding (`errors="replace"`).
   - Splits content into cue blocks and locates each block's timestamp line so
     numeric cue indices are safely ignored.
   - Strips formatting/HTML tags (e.g. `<i>`, `<font>`, `<c>`), decodes HTML
     entities, and collapses internal whitespace.
   - Skips empty lines and consecutive duplicate lines (common in YouTube
     auto-captions).
   - Joins lines with `\n` (or `" "` when `--join` is passed).
5. Writes each `.txt` file to the output directory and moves the matching
   `.srt` file there unless `--delete-srt` is set.

## Code documentation

### `src/youtube_subtitle_extractor/main.py`

#### `srt_to_plaintext(srt_path: Path, join_lines: bool = False) -> str`

Parses an SRT file and returns cleaned plaintext.

- **Parameters:**
  - `srt_path` — path to the `.srt` file produced by `yt-dlp`.
  - `join_lines` — when `True`, joins cues with spaces instead of newlines.
- **Returns:** cleaned plaintext string.

#### `parse_args() -> argparse.Namespace`

Defines and parses all CLI flags and positional URL arguments.

#### `main() -> None`

The CLI entry point (registered as `youtube-subtitle-extractor` in
`pyproject.toml`). Configures and runs `yt_dlp.YoutubeDL` in a temporary
directory, converts downloaded `.srt` files via `srt_to_plaintext()`, saves
outputs to `--output-dir`, and handles missing subtitles or missing `ffmpeg`.

### `src/youtube_subtitle_extractor/__init__.py`

Package marker exposing `__version__`.

## Requirements

- Python >= 3.14
- `yt-dlp` (declared in `pyproject.toml`)
- `ffmpeg` *(optional, recommended)* — converts non-SRT formats (like VTT) to
  `.srt` when YouTube does not serve `.srt` directly

## License

MIT — see `LICENSE`.

## Author

Arnob90 (<arnob8066@gmail.com>) — see `pyproject.toml`.
