#!/usr/bin/env python3
"""Download YouTube subtitles in SRT format using yt-dlp and convert them to plaintext."""

import argparse
import html
import re
import shutil
import sys
import tempfile
from pathlib import Path

import yt_dlp

TIMESTAMP_RE = re.compile(
    r"^\d{2}:\d{2}:\d{2}[,.]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[,.]\d{3}"
)
TAG_RE = re.compile(r"<[^>]+>")


def srt_to_plaintext(srt_path: Path, join_lines: bool = False) -> str:
    """Parse an SRT file and return cleaned plaintext."""
    content = srt_path.read_text(encoding="utf-8-sig", errors="replace")
    blocks = re.split(r"\r?\n\s*\r?\n", content.strip())

    cleaned_lines: list[str] = []
    prev_line: str | None = None

    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue

        # Locate the timestamp line so numeric cue indices are ignored safely
        ts_idx = next(
            (i for i, line in enumerate(lines) if TIMESTAMP_RE.match(line)),
            None,
        )
        text_lines = lines[ts_idx + 1 :] if ts_idx is not None else lines

        for line in text_lines:
            # Remove formatting tags (e.g. <i>, <font>, <c>) and decode HTML entities
            line = TAG_RE.sub("", line)
            line = html.unescape(line)
            line = " ".join(line.split())

            # Skip empty lines and consecutive duplicates (common in YouTube auto-subs)
            if not line or line == prev_line:
                continue

            cleaned_lines.append(line)
            prev_line = line

    return (" " if join_lines else "\n").join(cleaned_lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Download YouTube subtitles as SRT via yt-dlp and convert them to plaintext."
    )
    parser.add_argument(
        "urls",
        nargs="+",
        help="One or more YouTube video or playlist URLs.",
    )
    parser.add_argument(
        "--write-subs",
        "--write-sub",
        action="store_true",
        help="Download manually uploaded subtitles.",
    )
    parser.add_argument(
        "--write-auto-subs",
        "--write-auto-sub",
        action="store_true",
        help="Download auto-generated subtitles.",
    )
    parser.add_argument(
        "--lang",
        "--sub-langs",
        dest="lang",
        default="en",
        help="Comma-separated subtitle language code(s) (e.g. en, en,bn, all,-live_chat). Default: en",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        default=".",
        help="Directory to save the output files. Default: current directory.",
    )
    parser.add_argument(
        "--delete-srt",
        action="store_true",
        help="Delete the .srt file(s) after converting to .txt.",
    )
    parser.add_argument(
        "--join",
        action="store_true",
        help="Join all subtitle lines into a single paragraph instead of one line per cue.",
    )
    parser.add_argument(
        "--no-playlist",
        action="store_true",
        help="Download only the single video if the URL includes a playlist.",
    )
    parser.add_argument(
        "--cookies-from-browser",
        help="Load cookies from a browser (e.g. chrome, firefox) for private videos.",
    )
    return parser.parse_args()


def parse_cookies_from_browser(
    value: str,
) -> tuple[str, str | None, str | None, str | None]:
    m = re.fullmatch(
        r"(?P<name>[^+:]+)(?:\+(?P<keyring>[^:]+))?(?::(?!:)(?P<profile>.+?))?(?:::(?P<container>.+))?",
        value.strip(),
    )
    if not m:
        raise ValueError(f"Invalid --cookies-from-browser value: {value!r}")
    keyring = m.group("keyring")
    return (
        m.group("name").lower(),
        m.group("profile"),
        keyring.upper() if keyring else None,
        m.group("container"),
    )


def main() -> None:
    args = parse_args()

    write_subs = args.write_subs
    write_auto_subs = args.write_auto_subs
    if not write_subs and not write_auto_subs:
        print(
            "Neither --write-subs nor --write-auto-subs specified; defaulting to --write-subs."
        )
        write_subs = True

    langs = [code.strip() for code in args.lang.split(",") if code.strip()]
    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    has_ffmpeg = shutil.which("ffmpeg") is not None

    with tempfile.TemporaryDirectory() as tmp_dir:
        ydl_opts: dict = {
            "skip_download": True,
            "writesubtitles": write_subs,
            "writeautomaticsub": write_auto_subs,
            "subtitleslangs": langs,
            "subtitlesformat": "srt/vtt/best",
            "outtmpl": str(Path(tmp_dir) / "%(title)s [%(id)s].%(ext)s"),
            "noplaylist": args.no_playlist,
            "ignoreerrors": True,
        }
        if args.cookies_from_browser:
            ydl_opts["cookiesfrombrowser"] = parse_cookies_from_browser(
                args.cookies_from_browser
            )

        # Convert non-SRT formats (e.g. VTT) to SRT if ffmpeg is available
        if has_ffmpeg:
            ydl_opts["postprocessors"] = [
                {
                    "key": "FFmpegSubtitlesConvertor",
                    "format": "srt",
                    "when": "before_dl",
                }
            ]

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download(args.urls)

        tmp_path = Path(tmp_dir)
        srt_files = sorted(tmp_path.glob("*.srt"))

        if not srt_files:
            non_srt = [p.name for p in tmp_path.iterdir() if p.is_file()]
            if non_srt and not has_ffmpeg:
                print(
                    f"Downloaded {non_srt}, but ffmpeg is not installed to convert them to .srt.",
                    file=sys.stderr,
                )
            else:
                print("No matching subtitles were found/downloaded.", file=sys.stderr)
            sys.exit(1)

        for srt_file in srt_files:
            text = srt_to_plaintext(srt_file, join_lines=args.join)
            txt_dest = output_dir / srt_file.with_suffix(".txt").name
            txt_dest.write_text(text + "\n", encoding="utf-8")
            print(f"Saved plaintext: {txt_dest}")

            if not args.delete_srt:
                srt_dest = output_dir / srt_file.name
                shutil.move(str(srt_file), str(srt_dest))
                print(f"Saved SRT:       {srt_dest}")


if __name__ == "__main__":
    main()
