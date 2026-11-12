"""Prototype: read a local json3 subtitle file and print its plaintext.

This is the original standalone prototype that the package's
``parse_json3_to_text`` function in ``src/sub_extractor/main.py`` is based on.
It takes a json3 file path as its first CLI argument and prints the
whitespace-normalized transcript to stdout.

Usage::

    python examples/prototype.py path/to/subtitles.json3
"""

import json
import pathlib
import sys

input_file = pathlib.Path(sys.argv[1]).resolve()

with open(input_file, encoding="utf-8") as file:
    input_file_parsed = json.load(file)

text_segments = []
events = input_file_parsed.get("events", [])

for event in events:
    if "segs" in event:
        for seg in event["segs"]:
            # Safely get utf8 text, replacing newline characters with a single space
            req_text = seg.get("utf8", "").replace("\n", " ")
            text_segments.append(req_text)

# Join and normalize whitespace
cleaned_text = " ".join("".join(text_segments).split())
print(cleaned_text)
