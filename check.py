"""Exercise the documented CLI with a real fixture and targeted edge cases."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def invoke(path):
    return subprocess.run([sys.executable, "-X", "utf8", "app.py", str(path), "--json"], cwd=ROOT,
                          text=True, capture_output=True, encoding="utf-8", timeout=15)


def rejects(payload):
    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "bad.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        result = invoke(path)
        assert result.returncode == 2 and "error:" in result.stderr.lower(), result


sample = invoke("sample.json")
assert sample.returncode == 0, sample.stderr
report = json.loads(sample.stdout)
rejects([])

from core import analyze
from xml.etree import ElementTree

assert report["scale"] == 0.75
assert [line["font_mm"] for line in report["lines"]] == [7.5, 4.5, 3]
assert [line["top_mm"] for line in report["lines"]] == [5.5, 14.5, 20.5]
assert report["lines"][0]["left_mm"] == 5 and report["lines"][0]["width_mm"] == 81
document = subprocess.run([sys.executable, "app.py", "sample.json", "--svg"], cwd=ROOT,
                          text=True, capture_output=True, encoding="utf-8", timeout=15, check=True)
parsed = ElementTree.fromstring(document.stdout)
assert parsed.attrib["width"] == "91mm"
assert [node.text for node in parsed.findall("{http://www.w3.org/2000/svg}text")] == [
    "SURF CLUB POSTCARD", "North & Jetty", "2026-12-04"
]
assert "&amp;" in document.stdout
single = analyze({"width_mm": 60, "height_mm": 20, "title": "One note", "align": "left"})
assert single["lines"][0]["left_mm"] == 4 and single["lines"][0]["top_mm"] == 5
rejects({"width_mm": 12, "height_mm": 12, "title": "A" * 100})
rejects({"width_mm": 60, "height_mm": 20, "subtitle": "No title"})

print("Synthetic sample and edge cases passed.")
