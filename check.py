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

root = Path(__file__).resolve().parent
with TemporaryDirectory() as directory:
    path = Path(directory) / "case.json"
    data = json.loads((root / "sample.json").read_text(encoding="utf-8"))
    data.update({'title': 'X', 'width_mm': 60, 'height_mm': 60, 'subtitle': '', 'date': '', 'preferred_font_mm': {'title': 8}})
    path.write_text(json.dumps(data), encoding="utf-8-sig")
    args = [sys.executable, "app.py"] + [str(path)]
    text = subprocess.check_output(args, cwd=root, timeout=30)
    assert b"Block height mm:" in text
    args.append("--json")
    actual = json.loads(subprocess.check_output(args, cwd=root, timeout=30))
    assert actual["block_height_mm"] == 8, actual

    data.update({'title': ''})
    path.write_text(json.dumps(data), encoding="utf-8")
    bad = subprocess.run(args, cwd=root, capture_output=True, timeout=30)
    assert bad.returncode == 2 and bad.stderr and not bad.stdout, bad
print("block_height_mm and input validation passed.")
