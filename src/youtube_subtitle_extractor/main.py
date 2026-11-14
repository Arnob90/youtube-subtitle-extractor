"""YouTube Subtitle Extractor CLI: download YouTube subtitles and print as plaintext."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
import tempfile

import yt_dlp
from yt_dlp.utils import YoutubeDLError


def parse_json3_to_text(json3_path: pathlib.Path) -> str:
    """Read a json3 subtitle file and return normalized plaintext."""
    with open(json3_path, encoding="utf-8") as f:
        data = json.load(f)

    text_segments: list[str] = []
    events = data.get("events", [])

    for event in events:
        if "segs" in event:
            for seg in event["segs"]:
                req_text = seg.get("utf8", "").replace("\n", " ")
                text_segments.append(req_text)

    return " ".join("".join(text_segments).split())


def main() -> None:
    """Download YouTube subtitles in json3 and print them as plaintext."""
    parser = argparse.ArgumentParser(
        prog="youtube-subtitle-extractor",
        description="Extract YouTube subtitles as plaintext.",
    )
    parser.add_argument(
        "url",
        help="YouTube video URL",
    )
    parser.add_argument(
        "--lang",
        default="en",
        help="Subtitle language code (default: en)",
    )
    args = parser.parse_args()

    with tempfile.TemporaryDirectory() as tmpdir:
        out_template = pathlib.Path(tmpdir) / "%(id)s.%(ext)s"

        ydl_opts: dict = {
            "skip_download": True,
            "writesubs": True,
            "writeautomaticsub": True,
            "subtitlesformat": "json3",
            "subtitleslangs": [args.lang],
            "outtmpl": str(out_template),
            "quiet": True,
            "noprogress": True,
            "no_warnings": True,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([args.url])
        except YoutubeDLError as exc:
            print(f"Error downloading subtitles: {exc}", file=sys.stderr)
            sys.exit(1)

        json3_files = list(pathlib.Path(tmpdir).glob("*.json3"))
        if not json3_files:
            print("No subtitle file was produced.", file=sys.stderr)
            sys.exit(1)

        plaintext = parse_json3_to_text(json3_files[0])
        print(plaintext)


if __name__ == "__main__":
    main()