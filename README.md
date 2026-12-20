# Postcard Title Stamp Layout

Fit synthetic title, subtitle, and date lines into a postcard stamp area and export their positions.

![Terminal capture of the synthetic sample](docs/demo.webp)

## Run

Run the bundled sample and checks from this folder with Python 3.11 or later.

```sh
python app.py sample.json
python check.py
```

Add `--json` to print the full report as JSON.

## Input and interpretation

Set the stamp width, height, margins, and gaps in millimeters. Enter a required title and optional subtitle and date using printable ASCII. The layout estimates each line as equal-width cells. The default cell width is 0.6 times its font size. Change character_width_ratio to use a different design cell. The default preferred role sizes are 10, 6, and 4 mm, and the default minimum font size is 2 mm.

The solver finds the largest common scale that preserves the preferred size ratios and fits all lines into the margin box. The JSON includes each line's left edge, top, baseline, width, and font size, measured from the upper-left corner. The SVG sets physical dimensions and explicitly fits the text lengths. Glyph outlines and baseline metrics still depend on the chosen viewer and font.

Run python app.py sample.json --svg > stamp.svg to export an SVG preview. Use --json for the full numeric layout.

## Report field `block_height_mm`

Measure the scaled text block including interline gaps in millimetres. Input files support UTF-8 with or without a byte order mark.
