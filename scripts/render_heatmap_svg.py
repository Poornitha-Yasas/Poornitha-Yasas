"""
render_heatmap_svg.py — render contrib-heatmap.svg from data/contributions.json
  • Obsidian dark terminal card (#09090f) with Indigo -> Magenta -> Coral heat ramp
  • 53 weeks x 7 days (Sun -> Sat), month labels, day labels
  • Diagonal SMIL opacity reveal animation (plays once, freezes cleanly)
  • Stats footer: total contributions, current streak, longest streak + legend

Usage:
  python scripts/render_heatmap_svg.py
"""

import json
from datetime import date, timedelta
from pathlib import Path


DATA_FILE = "data/contributions.json"
OUT = "contrib-heatmap.svg"

CELL = 11
GAP = 3
WEEKS = 53
DAYS = 7

PAD_L = 38
PAD_T = 32
PAD_B = 46
PAD_R = 16

SVG_W = PAD_L + WEEKS * (CELL + GAP) - GAP + PAD_R
SVG_H = PAD_T + DAYS * (CELL + GAP) - GAP + PAD_B

BG = "#09090f"
CORAL = "#FF4D4D"
MAGENTA = "#C026D3"
INDIGO = "#4F46E5"
TEXT_MAIN = "#d4d4d8"
TEXT_MUTED = "#71717a"

# Brand Obsidian -> Indigo -> Plum -> Magenta -> Coral ramp
PALETTE = [
    "#161622",  # 0 - no contributions
    "#3b1d5e",  # 1 - low
    "#7c2294",  # 2 - moderate
    "#C026D3",  # 3 - active
    "#FF4D4D",  # 4 - peak
]

FONT = '"Courier New", Courier, monospace'
FONT_SM = 9.5
FONT_MED = 10.5

DOW_LABELS = ["", "Mon", "", "Wed", "", "Fri", ""]

CELL_DUR = 0.28
DIAG_STEP = 0.011


def build_grid(days_data: dict) -> tuple[list, dict]:
    today = date.today()
    days_since_sun = (today.weekday() + 1) % 7
    this_sunday = today - timedelta(days=days_since_sun)
    first_sunday = this_sunday - timedelta(weeks=52)

    cells = []
    month_labels = {}

    for col in range(WEEKS):
        week_start = first_sunday + timedelta(weeks=col)
        for row in range(DAYS):
            d = week_start + timedelta(days=row)
            ds = d.isoformat()
            info = days_data.get(ds, {})
            level = min(int(info.get("level", 0)), len(PALETTE) - 1)
            count = int(info.get("count", 0))
            cells.append((col, row, ds, level, count))

            if d.day == 1 and col not in month_labels:
                # Avoid cramped label at very last column
                if col <= WEEKS - 2:
                    month_labels[col] = d.strftime("%b")

    return cells, month_labels


def cell_xy(col: int, row: int) -> tuple[float, float]:
    x = PAD_L + col * (CELL + GAP)
    y = PAD_T + row * (CELL + GAP)
    return x, y


def render(data: dict) -> str:
    days_map = {d["date"]: d for d in data.get("days", [])}
    cells, month_labels = build_grid(days_map)

    total = data.get("total", 0)
    cur_streak = data.get("current_streak", 0)
    long_streak = data.get("longest_streak", 0)
    today_iso = date.today().isoformat()

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_W}" height="{SVG_H}" viewBox="0 0 {SVG_W} {SVG_H}">',
        "<defs>",
        f'  <linearGradient id="hmBorder" x1="0" y1="0" x2="{SVG_W}" y2="{SVG_H}" gradientUnits="userSpaceOnUse">',
        f'    <stop offset="0%" stop-color="{CORAL}" stop-opacity="0.65"/>',
        f'    <stop offset="50%" stop-color="{MAGENTA}" stop-opacity="0.65"/>',
        f'    <stop offset="100%" stop-color="{INDIGO}" stop-opacity="0.65"/>',
        "  </linearGradient>",
        f'  <linearGradient id="hmBar" x1="0" y1="0" x2="{SVG_W}" y2="0" gradientUnits="userSpaceOnUse">',
        f'    <stop offset="0%" stop-color="{CORAL}"/>',
        f'    <stop offset="50%" stop-color="{MAGENTA}"/>',
        f'    <stop offset="100%" stop-color="{INDIGO}"/>',
        "  </linearGradient>",
        "</defs>",
        f"<style>text {{ font-family: {FONT}; }}</style>",

        # Obsidian card + border + top accent bar
        f'<rect width="{SVG_W}" height="{SVG_H}" fill="{BG}" rx="10"/>',
        f'<rect x="0.75" y="0.75" width="{SVG_W - 1.5}" height="{SVG_H - 1.5}" fill="none" stroke="url(#hmBorder)" stroke-width="1" rx="9.5"/>',
        f'<rect x="20" y="0.5" width="{SVG_W - 40}" height="2" fill="url(#hmBar)" rx="1"/>',
    ]

    # Month labels
    for col, name in month_labels.items():
        x, _ = cell_xy(col, 0)
        y = PAD_T - 9
        parts.append(f'<text x="{x:.0f}" y="{y}" font-size="{FONT_SM}" fill="{TEXT_MUTED}">{name}</text>')

    # Day-of-week labels
    for row, label in enumerate(DOW_LABELS):
        if not label:
            continue
        _, y = cell_xy(0, row)
        baseline = y + CELL - 1.5
        parts.append(f'<text x="12" y="{baseline:.0f}" font-size="{FONT_SM}" fill="{TEXT_MUTED}">{label}</text>')

    # Heatmap cells
    for col, row, ds, level, count in cells:
        x, y = cell_xy(col, row)
        color = PALETTE[level]
        delay = (col + row) * DIAG_STEP
        tip = f"{count} contribution{'s' if count != 1 else ''} on {ds}"
        future = ds > today_iso
        fill_opacity = "0.22" if future else "1"

        parts.append(
            f'<rect x="{x:.0f}" y="{y:.0f}" width="{CELL}" height="{CELL}" rx="2.5" '
            f'fill="{color}" fill-opacity="{fill_opacity}" opacity="0">'
            f'<animate attributeName="opacity" from="0" to="1" '
            f'dur="{CELL_DUR}s" begin="{delay:.3f}s" fill="freeze"/>'
            f"<title>{tip}</title>"
            f"</rect>"
        )

    # Bottom footer bar: stats on left/center, legend on right
    footer_y = PAD_T + DAYS * (CELL + GAP) - GAP + 25
    parts.append(
        f'<text x="{PAD_L}" y="{footer_y}" font-size="{FONT_MED}" fill="{TEXT_MAIN}">'
        f'<tspan font-weight="bold" fill="#FF6B6B">{total:,}</tspan>'
        f'<tspan fill="{TEXT_MUTED}"> contributions (last 12m)  ·  </tspan>'
        f'<tspan fill="{TEXT_MUTED}">Streak: </tspan>'
        f'<tspan font-weight="bold" fill="#E879F9">{cur_streak}d</tspan>'
        f'<tspan fill="{TEXT_MUTED}">  ·  Best: </tspan>'
        f'<tspan font-weight="bold" fill="#818CF8">{long_streak}d</tspan>'
        f"</text>"
    )

    legend_y = footer_y - CELL + 2
    legend_w = len(PALETTE) * (CELL + 3) - 3
    legend_x = SVG_W - PAD_R - legend_w - 34

    parts.append(
        f'<text x="{legend_x - 6}" y="{footer_y}" font-size="{FONT_SM}" fill="{TEXT_MUTED}" text-anchor="end">Less</text>'
    )
    for i, pal in enumerate(PALETTE):
        lx = legend_x + i * (CELL + 3)
        parts.append(f'<rect x="{lx:.0f}" y="{legend_y:.0f}" width="{CELL}" height="{CELL}" rx="2.5" fill="{pal}"/>')
    more_x = legend_x + legend_w + 6
    parts.append(f'<text x="{more_x}" y="{footer_y}" font-size="{FONT_SM}" fill="{TEXT_MUTED}">More</text>')

    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    print(f"Reading {DATA_FILE}...")
    data = json.loads(Path(DATA_FILE).read_text(encoding="utf-8"))
    svg = render(data)
    Path(OUT).write_text(svg, encoding="utf-8")
    print(
        f"Saved -> {OUT} ({SVG_W}x{SVG_H}px) | "
        f"{len(data.get('days', []))} days | {data.get('total', 0):,} contributions"
    )
