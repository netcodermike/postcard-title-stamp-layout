"""Align a three-line postcard stamp in a bounded monospace grid."""

from html import escape
from math import isfinite

ROLES = ("title", "subtitle", "date")
DEFAULT_SIZES = (10, 6, 4)


def real(value, field, minimum=0, maximum=2000):
    if type(value) not in (int, float) or not minimum <= value <= maximum or not isfinite(value):
        raise ValueError(f"{field} must be between {minimum} and {maximum}")
    return float(value)


def analyze(data):
    width = real(data.get("width_mm"), "width_mm", 1)
    height = real(data.get("height_mm"), "height_mm", 1)
    margin = real(data.get("margin_mm", 4), "margin_mm")
    gap = real(data.get("gap_mm", 1.5), "gap_mm")
    ratio = real(data.get("character_width_ratio", 0.6), "character_width_ratio", 0.1, 2)
    minimum = real(data.get("minimum_font_mm", 2), "minimum_font_mm", 0.1, 100)
    align = data.get("align", "center")
    if align not in ("center", "left"):
        raise ValueError("align must be center or left")
    box_w = width - 2 * margin
    box_h = height - 2 * margin
    max_sizes = data.get("preferred_font_mm", {})
    if not isinstance(max_sizes, dict):
        raise ValueError("preferred_font_mm must be an object keyed by role")
    lines = []
    for role, default in zip(ROLES, DEFAULT_SIZES):
        text = data.get(role, "")
        if not isinstance(text, str) or len(text) > 120 or any(not 32 <= ord(char) <= 126 for char in text):
            raise ValueError(f"{role} needs at most 120 printable ASCII characters")
        actual = text.strip()
        if actual:
            lines.append((role, actual, real(max_sizes.get(role, default), f"preferred {role} size", minimum, 100)))
    reserved = gap * (len(lines) - 1)
    if not lines or not data.get("title", "").strip():
        raise ValueError("a title is required")
    if box_w <= 0 or box_h <= reserved:
        raise ValueError("margins and gaps leave no room for text")
    scale = min(1, (box_h - reserved) / sum(size for _, _, size in lines),
                *(box_w / (len(text) * size * ratio) for _, text, size in lines))
    if any(size * scale < minimum for _, _, size in lines):
        raise ValueError("the text cannot fit at the minimum font size")
    block_height = sum(size * scale for _, _, size in lines) + reserved
    top = (height - block_height) / 2
    formatted = []
    for role, text, original_size in lines:
        font_size = original_size * scale
        text_width = len(text) * font_size * ratio
        left = (width - text_width) / 2 if align == "center" else margin
        formatted.append({"role": role, "text": text, "left_mm": round(left, 7),
                          "top_mm": round(top, 7), "baseline_mm": round(top + 0.8 * font_size, 7),
                          "font_mm": round(font_size, 7), "width_mm": round(text_width, 7)})
        top += font_size + gap
    return {"block_height_mm": round(block_height, 7), "width_mm": width, "height_mm": height, "margin_mm": margin,
            "scale": round(scale, 7), "align": align, "lines": formatted}


def svg(report):
    width, height = (report[key] for key in ("width_mm", "height_mm"))
    padding = report["margin_mm"]
    rows = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" '
            f'width="{width:g}mm" height="{height:g}mm" role="img">',
            '  <title>Postcard stamp layout</title>',
            f'  <rect x="0" y="0" width="{width:g}" height="{height:g}" fill="#fdf3d9"/>',
            f'  <rect x="{padding:g}" y="{padding:g}" width="{width - 2 * padding:g}" '
            f'height="{height - 2 * padding:g}" fill="none" stroke="#af7a40" stroke-width="0.2"/>']
    for line in report["lines"]:
        rows.append(f'  <text x="{line["left_mm"]}" y="{line["baseline_mm"]}" font-family="monospace" '
                    f'font-size="{line["font_mm"]}" textLength="{line["width_mm"]}" '
                    f'lengthAdjust="spacingAndGlyphs" xml:space="preserve" fill="#352135">'
                    f'{escape(line["text"])}</text>')
    return "\n".join([*rows, "</svg>"])


def render(report):
    rows = [f'Stamp {report["width_mm"]:g} × {report["height_mm"]:g} mm  |  Alignment: {report["align"]}',
            f'Common font scale: {report["scale"]:.1%}  |  Margin: {report["margin_mm"]:g} mm', "",
            f'{"Line":<10} {"Left":>8} {"Top":>8} {"Baseline":>10} {"Font":>8} {"Width":>8}',
            "-" * 62]
    for entry in report["lines"]:
        rows.append(f'{entry["role"]:<10} {entry["left_mm"]:>8.2f} {entry["top_mm"]:>8.2f} '
                    f'{entry["baseline_mm"]:>10.2f} {entry["font_mm"]:>8.2f} {entry["width_mm"]:>8.2f}')
        rows.append(f'  {entry["text"]}')
    rows.append(f'Block height mm: {report["block_height_mm"]}')
    return "\n".join([*rows, "", "Use --svg for a printable preview or --json for positions."])
