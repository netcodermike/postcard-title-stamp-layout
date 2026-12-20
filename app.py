"""Load a JSON fixture and display the project's report."""

import argparse
from decimal import DecimalException
import json
from pathlib import Path

from core import analyze, render, svg


def object_from_pairs(items):
    data = {}
    for key, value in items:
        if key in data:
            raise ValueError(f"duplicate JSON key {key}")
        data[key] = value
    return data


def invalid_constant(value):
    raise ValueError(f"invalid JSON number {value}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    formats = parser.add_mutually_exclusive_group()
    formats.add_argument("--svg", action="store_true", help="write a printable SVG preview")
    formats.add_argument("--json", action="store_true", help="write the complete structured result")
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8-sig"), parse_float=float,
                          object_pairs_hook=object_from_pairs, parse_constant=invalid_constant)
        if not isinstance(data, dict):
            raise ValueError("the input must be a JSON object")
        report = analyze(data)
    except (OSError, ValueError, DecimalException, OverflowError) as error:
        parser.error(str(error))
    output = json.dumps(report, indent=2, allow_nan=False) if args.json else render(report)
    print(svg(report) if args.svg else output)


if __name__ == "__main__":
    main()
