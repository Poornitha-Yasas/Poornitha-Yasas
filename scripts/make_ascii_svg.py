"""
make_ascii_svg.py — turn source-prepped.png into animated ascii-portrait.svg
  • Obsidian dark terminal frame (#09090f) with Coral -> Magenta -> Indigo brand gradient
  • Each row wipes left->right via SMIL clipPath + CSS opacity fade (plays once, freezes)
  • Works inside GitHub README <img> tags with zero JavaScript
  • Supports --emblem mode to render a stylized brand monogram ASCII card before a photo is added

Usage:
  python scripts/make_ascii_svg.py                   # uses source-prepped.png
  python scripts/make_ascii_svg.py --emblem          # renders brand monogram ASCII card
  python scripts/make_ascii_svg.py --invert          # inverted density ramp
"""

import argparse
from pathlib import Path

import cv2
import numpy as np


SRC = "source-prepped.png"
OUT = "ascii-portrait.svg"

COLS = 68               # character columns
ASPECT = 0.48           # monospace height/width correction
FONT_PX = 9.5           # font-size in px
FONT_W = 5.75           # px per char at 9.5px Courier New
LINE_H = 11.2           # px per line

BG = "#09090f"
CORAL = "#FF6B6B"
MAGENTA = "#E879F9"
INDIGO = "#818CF8"
BORDER_DIM = "#26263a"

# Brighter pixels -> denser characters on dark obsidian background
RAMP = " .:-=+*#%@"

WIPE_DUR = 0.12
TOTAL_SECS = 2.4


def render_emblem_canvas(width: int = 440, height: int = 420) -> np.ndarray:
    """Create a high-contrast greyscale canvas of Poornitha's geometric brand emblem."""
    canvas = np.zeros((height, width), dtype=np.uint8)

    # Subtle outer frame corners & orbital ring
    cx, cy = width // 2, int(height * 0.45)
    cv2.circle(canvas, (cx, cy), 146, 75, 2, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 126, 45, 1, cv2.LINE_AA)

    # Geometric interlocking ribbon mark inspired by public/images/favicon.svg
    # Left ribbon segment
    left_poly = np.array([
        [cx - 82, cy - 115],
        [cx - 56, cy - 115],
        [cx + 6, cy - 52],
        [cx + 6, cy + 4],
        [cx - 56, cy + 68],
        [cx - 82, cy + 68],
    ], dtype=np.int32)
    cv2.fillPoly(canvas, [left_poly], 235)

    # Inner cutout on left for crisp contrast
    left_cut = np.array([
        [cx - 54, cy - 68],
        [cx - 22, cy - 36],
        [cx - 22, cy - 8],
        [cx - 54, cy + 24],
    ], dtype=np.int32)
    cv2.fillPoly(canvas, [left_cut], 40)

    # Right interlocking ribbon segment
    right_poly = np.array([
        [cx + 82, cy + 115],
        [cx + 56, cy + 115],
        [cx - 6, cy + 52],
        [cx - 6, cy - 4],
        [cx + 56, cy - 68],
        [cx + 82, cy - 68],
    ], dtype=np.int32)
    cv2.fillPoly(canvas, [right_poly], 255)

    right_cut = np.array([
        [cx + 54, cy + 68],
        [cx + 22, cy + 36],
        [cx + 22, cy + 8],
        [cx + 54, cy - 24],
    ], dtype=np.int32)
    cv2.fillPoly(canvas, [right_cut], 55)

    # Subtle glowing center diamond node
    diamond = np.array([
        [cx, cy - 22],
        [cx + 22, cy],
        [cx, cy + 22],
        [cx - 22, cy],
    ], dtype=np.int32)
    cv2.fillPoly(canvas, [diamond], 190)

    # Corner tech reticles
    for px, py in [(28, 28), (width - 28, 28), (28, height - 54), (width - 28, height - 54)]:
        cv2.circle(canvas, (px, py), 6, 130, -1, cv2.LINE_AA)

    # Subtle blur so ASCII shades smoothly along edges
    canvas = cv2.GaussianBlur(canvas, (5, 5), 0)
    return canvas


def array_to_ascii(arr: np.ndarray, invert: bool = False) -> list[str]:
    h, w = arr.shape[:2]
    rows = max(1, int(COLS * (h / max(w, 1)) * ASPECT))
    resized = cv2.resize(arr, (COLS, rows), interpolation=cv2.INTER_AREA)

    ramp = RAMP[::-1] if invert else RAMP
    ramp_len = len(ramp) - 1

    lines: list[str] = []
    for row in resized:
        line = "".join(ramp[int(int(v) / 255 * ramp_len)] for v in row)
        lines.append(line)
    return lines


def img_to_ascii(src: str, invert: bool = False) -> list[str]:
    arr = cv2.imread(src, cv2.IMREAD_GRAYSCALE)
    if arr is None:
        raise FileNotFoundError(f"Could not read prepped image: {src}")
    return array_to_ascii(arr, invert=invert)


def build_svg(lines: list[str], caption: str = "poornitha // ascii.render") -> str:
    n_rows = len(lines)
    n_cols = max(len(l) for l in lines)

    pad_x = 14
    header_h = 30
    footer_h = 22
    content_w = n_cols * FONT_W
    svg_w = content_w + pad_x * 2
    svg_h = header_h + n_rows * LINE_H + footer_h

    row_delay = TOTAL_SECS / max(n_rows, 1)

    css_rules = [
        "<style>",
        f'text.art {{ font-family: "Courier New", Courier, monospace; font-size: {FONT_PX}px; fill: url(#brandText); }}',
        'text.ui { font-family: "Courier New", Courier, monospace; }',
        "@keyframes fin { from { opacity: 0; } to { opacity: 1; } }",
        ".row { animation: fin 0.3s ease-out both; }",
    ]
    for i in range(n_rows):
        delay = i * row_delay
        css_rules.append(f".r{i} {{ animation-delay: {delay:.3f}s; }}")
    css_rules.append("</style>")

    defs_parts = [
        "<defs>",
        f'  <linearGradient id="brandBorder" x1="0" y1="0" x2="{svg_w:.0f}" y2="{svg_h:.0f}" gradientUnits="userSpaceOnUse">',
        '    <stop offset="0%" stop-color="#FF4D4D" stop-opacity="0.7"/>',
        '    <stop offset="50%" stop-color="#C026D3" stop-opacity="0.7"/>',
        '    <stop offset="100%" stop-color="#4F46E5" stop-opacity="0.7"/>',
        "  </linearGradient>",
        f'  <linearGradient id="brandBar" x1="0" y1="0" x2="{svg_w:.0f}" y2="0" gradientUnits="userSpaceOnUse">',
        '    <stop offset="0%" stop-color="#FF4D4D"/>',
        '    <stop offset="50%" stop-color="#C026D3"/>',
        '    <stop offset="100%" stop-color="#4F46E5"/>',
        "  </linearGradient>",
        f'  <linearGradient id="brandText" x1="0" y1="{header_h}" x2="{svg_w:.0f}" y2="{svg_h:.0f}" gradientUnits="userSpaceOnUse">',
        f'    <stop offset="0%" stop-color="{CORAL}"/>',
        f'    <stop offset="52%" stop-color="{MAGENTA}"/>',
        f'    <stop offset="100%" stop-color="{INDIGO}"/>',
        "  </linearGradient>",
    ]
    for i in range(n_rows):
        delay = i * row_delay
        y = header_h + i * LINE_H
        defs_parts.append(
            f'  <clipPath id="r{i}">'
            f'<rect x="{pad_x}" y="{y:.1f}" width="0" height="{LINE_H + 1:.1f}">'
            f'<animate attributeName="width" from="0" to="{content_w + 4:.1f}" '
            f'dur="{WIPE_DUR}s" begin="{delay:.3f}s" fill="freeze"/>'
            f"</rect></clipPath>"
        )
    defs_parts.append("</defs>")

    text_parts = []
    for i, line in enumerate(lines):
        baseline = header_h + (i + 1) * LINE_H
        safe = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        text_parts.append(
            f'<text class="art row r{i}" x="{pad_x}" y="{baseline:.1f}" '
            f'xml:space="preserve" clip-path="url(#r{i})">{safe}</text>'
        )

    svg = "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{svg_w:.0f}" height="{svg_h:.0f}" '
        f'viewBox="0 0 {svg_w:.0f} {svg_h:.0f}">',
        "\n".join(defs_parts),
        "\n".join(css_rules),
        # Obsidian terminal card
        f'<rect width="{svg_w:.0f}" height="{svg_h:.0f}" fill="{BG}" rx="10"/>',
        f'<rect x="0.75" y="0.75" width="{svg_w - 1.5:.1f}" height="{svg_h - 1.5:.1f}" '
        f'fill="none" stroke="url(#brandBorder)" stroke-width="1" rx="9.5"/>',
        # Top gradient hairline accent
        f'<rect x="16" y="0.5" width="{svg_w - 32:.0f}" height="2" fill="url(#brandBar)" rx="1"/>',
        # Subtle terminal caption
        f'<circle cx="16" cy="16" r="3" fill="#FF4D4D" opacity="0.8"/>',
        f'<circle cx="27" cy="16" r="3" fill="#C026D3" opacity="0.8"/>',
        f'<circle cx="38" cy="16" r="3" fill="#4F46E5" opacity="0.8"/>',
        f'<text class="ui" x="{svg_w - 14:.0f}" y="19" text-anchor="end" '
        f'font-size="10" fill="#71717a">{caption}</text>',
        f'<line x1="12" y1="28" x2="{svg_w - 12:.0f}" y2="28" stroke="{BORDER_DIM}" stroke-width="1"/>',
        "\n".join(text_parts),
        # Bottom live badge
        f'<text class="ui" x="{svg_w / 2:.0f}" y="{svg_h - 8:.0f}" text-anchor="middle" '
        f'font-size="9.5" fill="#71717a">POORNITHA YASAS  ·  DEV &amp; QA</text>',
        "</svg>",
    ])
    return svg


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate animated ASCII portrait SVG.")
    parser.add_argument("--src", default=SRC, help="Prepped greyscale image path (default: source-prepped.png)")
    parser.add_argument("--out", default=OUT, help="Output SVG path (default: ascii-portrait.svg)")
    parser.add_argument("--emblem", action="store_true", help="Render stylized brand emblem instead of a photo")
    parser.add_argument("--invert", action="store_true", help="Invert ASCII brightness ramp")
    args = parser.parse_args()

    if args.emblem or not Path(args.src).exists():
        mode = "brand emblem"
        lines = array_to_ascii(render_emblem_canvas(), invert=args.invert)
        caption = "poornitha // brand.ascii"
    else:
        mode = args.src
        lines = img_to_ascii(args.src, invert=args.invert)
        caption = "poornitha // portrait.ascii"

    svg = build_svg(lines, caption=caption)
    Path(args.out).write_text(svg, encoding="utf-8")
    print(f"Generated {args.out} from {mode} ({max(len(l) for l in lines)} cols x {len(lines)} rows)")


if __name__ == "__main__":
    main()
