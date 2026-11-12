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
