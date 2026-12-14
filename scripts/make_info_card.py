"""
make_info_card.py — generate info-card.svg (Neofetch style, Obsidian + Coral/Magenta/Indigo)
  • macOS terminal chrome with signature portfolio brand gradient accents
  • Perfectly aligned monospace key/value pairs using xml:space="preserve"
  • CSS keyframe staggered line fade-in (no JS — plays inside GitHub <img> tags)
  • Authentic Neofetch color palette swatches at bottom

Usage:
  python scripts/make_info_card.py
  STATIC=1 python scripts/make_info_card.py   # frozen frame for quick local preview
"""

import os
from pathlib import Path


STATIC = os.environ.get("STATIC") == "1"
OUT = "info-card.svg"

HANDLE = "poornitha@dev"
SUBTITLE = "neofetch --profile"
DIVIDER = "\u2500" * 52

# (key, value) — keep values <= 44 chars so nothing clips inside 490px card
FIELDS = [
    ("OS",       "PoornithaOS v2026 // Obsidian"),
    ("Host",     "Sri Lanka  |  SLST (UTC+5:30)"),
    ("Campus",   "SLIIT — Undergraduate"),
    ("Role",     "IT & Web Developer + Software QA"),
    ("Frontend", "React · Angular · Vite · Tailwind · GSAP"),
    ("Testing",  "Playwright · Selenium · TestNG · JMeter"),
    ("Backend",  "Java · Spring Boot · Node.js · Appwrite"),
    ("Platform", "Android · Firebase · Gemini AI · Vercel"),
    ("Tools",    "Git · GitHub · Postman · IntelliJ · Jira"),
    ("LinkedIn", "linkedin.com/in/poornitha-yasas"),
    ("GitHub",   "github.com/Poornitha-Yasas"),
    ("Status",   "Available for Dev & QA Opportunities"),
]

# Portfolio Brand Palette (Obsidian + Coral / Magenta / Indigo)
BG = "#09090f"
HEADER_BG = "#11111d"
CORAL = "#FF4D4D"
MAGENTA = "#C026D3"
FUCHSIA_LT = "#E879F9"
INDIGO = "#4F46E5"
EMERALD = "#34D399"
TEXT_MAIN = "#e4e4e7"
TEXT_MUTED = "#71717a"
DIV_COLOR = "#3f3f58"

FONT = '"Courier New", Courier, monospace'

SVG_W = 490
FONT_PX = 12
LINE_H = 21
PAD_X = 20
TITLE_H = 38
SWATCH_H = 38

N_LINES = 2 + len(FIELDS) + 1  # prompt + divider + fields + swatches
SVG_H = TITLE_H + 14 + (len(FIELDS) + 2) * LINE_H + SWATCH_H


def encode(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def css_block() -> str:
    if STATIC:
        return "<style></style>"
    rules = [
        "@keyframes fin { from { opacity: 0; } to { opacity: 1; } }",
        "@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }",
        ".live-dot { animation: pulse 2.2s ease-in-out infinite; }",
    ]
    for i in range(N_LINES):
        delay = i * 0.065
        rules.append(f".l{i} {{ animation: fin 0.4s {delay:.2f}s both; }}")
    return "<style>\n" + "\n".join(rules) + "\n</style>"


def anim_attrs(i: int) -> str:
    if STATIC:
        return ""
    return f' class="l{i}" opacity="0"'


def make_svg() -> str:
    swatches = [
        "#FF4D4D", "#F43F5E", "#E879F9", "#C026D3",
        "#8B5CF6", "#4F46E5", "#34D399", "#E4E4E7",
    ]

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_W}" height="{SVG_H}" viewBox="0 0 {SVG_W} {SVG_H}">',
        "<defs>",
        f'  <linearGradient id="cardBorder" x1="0" y1="0" x2="{SVG_W}" y2="{SVG_H}" gradientUnits="userSpaceOnUse">',
        f'    <stop offset="0%" stop-color="{CORAL}" stop-opacity="0.7"/>',
        f'    <stop offset="50%" stop-color="{MAGENTA}" stop-opacity="0.7"/>',
        f'    <stop offset="100%" stop-color="{INDIGO}" stop-opacity="0.7"/>',
        "  </linearGradient>",
        f'  <linearGradient id="topBar" x1="0" y1="0" x2="{SVG_W}" y2="0" gradientUnits="userSpaceOnUse">',
        f'    <stop offset="0%" stop-color="{CORAL}"/>',
        f'    <stop offset="50%" stop-color="{MAGENTA}"/>',
        f'    <stop offset="100%" stop-color="{INDIGO}"/>',
        "  </linearGradient>",
        f'  <linearGradient id="titleGrad" x1="0" y1="0" x2="260" y2="0" gradientUnits="userSpaceOnUse">',
        f'    <stop offset="0%" stop-color="#FF6B6B"/>',
        f'    <stop offset="55%" stop-color="{FUCHSIA_LT}"/>',
        f'    <stop offset="100%" stop-color="#818CF8"/>',
        "  </linearGradient>",
        "</defs>",
        css_block(),

        # Background card + gradient border
        f'<rect width="{SVG_W}" height="{SVG_H}" fill="{BG}" rx="10"/>',
        f'<rect x="0.75" y="0.75" width="{SVG_W - 1.5}" height="{SVG_H - 1.5}" fill="none" stroke="url(#cardBorder)" stroke-width="1" rx="9.5"/>',

        # Title bar background
        f'<rect x="1" y="1" width="{SVG_W - 2}" height="{TITLE_H}" fill="{HEADER_BG}" rx="9"/>',
        f'<rect x="1" y="{TITLE_H - 10}" width="{SVG_W - 2}" height="11" fill="{HEADER_BG}"/>',
        f'<line x1="1" y1="{TITLE_H}" x2="{SVG_W - 1}" y2="{TITLE_H}" stroke="#232338" stroke-width="1"/>',

        # Top brand shimmer bar
        f'<rect x="18" y="0.5" width="{SVG_W - 36}" height="2" fill="url(#topBar)" rx="1"/>',

        # macOS window dots
        f'<circle cx="18" cy="{TITLE_H // 2}" r="4.5" fill="#ff5f56" opacity="0.88"/>',
        f'<circle cx="33" cy="{TITLE_H // 2}" r="4.5" fill="#ffbd2e" opacity="0.88"/>',
        f'<circle cx="48" cy="{TITLE_H // 2}" r="4.5" fill="#27c93f" opacity="0.88"/>',

        # Title bar handle
        f'<text x="66" y="{TITLE_H // 2 + 4}" font-family={FONT!r} font-size="12px" font-weight="bold" fill="url(#titleGrad)">{encode(HANDLE)}</text>',
        f'<text x="168" y="{TITLE_H // 2 + 4}" font-family={FONT!r} font-size="11px" fill="{TEXT_MUTED}">~ {encode(SUBTITLE)}</text>',

        # Live status pill on right of title bar
        f'<circle class="live-dot" cx="{SVG_W - 84}" cy="{TITLE_H // 2}" r="3.5" fill="{EMERALD}"/>',
        f'<text x="{SVG_W - 74}" y="{TITLE_H // 2 + 3.5}" font-family={FONT!r} font-size="10px" font-weight="bold" fill="{EMERALD}">AVAILABLE</text>',
    ]

    # Line 0: Prompt line
    y0 = TITLE_H + 22
    parts.append(
        f'<text{anim_attrs(0)} x="{PAD_X}" y="{y0}" font-family={FONT!r} font-size="{FONT_PX}px" xml:space="preserve">'
        f'<tspan font-weight="bold" fill="{CORAL}">poornitha</tspan>'
        f'<tspan fill="{TEXT_MUTED}">@</tspan>'
        f'<tspan font-weight="bold" fill="#818CF8">sliit-dev</tspan>'
        f'<tspan fill="{TEXT_MUTED}">  //  </tspan>'
        f'<tspan fill="{FUCHSIA_LT}">IT · Web · Software QA</tspan>'
        f"</text>"
    )

    # Line 1: Divider
    y1 = y0 + LINE_H - 4
    parts.append(
        f'<text{anim_attrs(1)} x="{PAD_X}" y="{y1}" font-family={FONT!r} font-size="11px" fill="{DIV_COLOR}">{encode(DIVIDER)}</text>'
    )

    # Lines 2..N: Key-value rows
    for idx, (key, val) in enumerate(FIELDS):
        line_i = idx + 2
        y = y1 + (idx + 1) * LINE_H
        padded_key = f"{key:<8}"

        # Highlight status row in emerald, alternate key accents gently across brand palette
        if key == "Status":
            key_color = EMERALD
            val_color = EMERALD
        elif idx < 4:
            key_color = "#FF6B6B"
            val_color = TEXT_MAIN
        elif idx < 9:
            key_color = FUCHSIA_LT
            val_color = TEXT_MAIN
        else:
            key_color = "#818CF8"
            val_color = TEXT_MAIN

        parts.append(
            f'<text{anim_attrs(line_i)} x="{PAD_X}" y="{y}" font-family={FONT!r} font-size="{FONT_PX}px" xml:space="preserve">'
            f'<tspan font-weight="bold" fill="{key_color}">{encode(padded_key)}</tspan>'
            f'<tspan fill="{DIV_COLOR}"> : </tspan>'
            f'<tspan fill="{val_color}">{encode(val)}</tspan>'
            f"</text>"
        )

    # Bottom Neofetch color swatch palette
    swatch_y = SVG_H - 26
    swatch_idx = 2 + len(FIELDS)
    swatch_group = [f'<g{anim_attrs(swatch_idx)}>']
    for s_i, color in enumerate(swatches):
        sx = PAD_X + s_i * 26
        swatch_group.append(f'  <rect x="{sx}" y="{swatch_y}" width="20" height="10" rx="2.5" fill="{color}"/>')
    swatch_group.append(
        f'  <text x="{SVG_W - PAD_X}" y="{swatch_y + 9}" text-anchor="end" '
        f'font-family={FONT!r} font-size="10px" fill="{TEXT_MUTED}">build · test · ship</text>'
    )
    swatch_group.append("</g>")
    parts.append("\n".join(swatch_group))

    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    mode = "STATIC" if STATIC else "animated"
    print(f"Generating {OUT} ({mode})...")
    Path(OUT).write_text(make_svg(), encoding="utf-8")
    print(f"Saved -> {OUT} ({SVG_W}x{SVG_H}px, {len(FIELDS)} fields)")
