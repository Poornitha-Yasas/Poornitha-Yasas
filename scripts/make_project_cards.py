"""
make_project_cards.py — generate custom obsidian-glass SVG showcase cards for README Featured Gallery
  • Matches Poornitha Yasas's portfolio aesthetic (#09090f + Coral/Magenta/Indigo accents)
  • Zero broken external screenshot links — renders crisply straight from the repo

Usage:
  python scripts/make_project_cards.py
"""

from pathlib import Path


OUT_DIR = Path("assets/cards")

W, H = 420, 195
BG = "#09090f"
PANEL = "#11111d"
FONT_SANS = '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'
FONT_MONO = '"Courier New", Courier, monospace'

PROJECTS = [
    {
        "slug": "portfolio",
        "category": "WEB PORTFOLIO",
        "status": "LIVE SITE",
        "status_color": "#34D399",
        "accent": "#FF4D4D",
        "accent2": "#C026D3",
        "accent_text": "#FF6B6B",
        "title": "Developer Portfolio",
        "line1": "Obsidian glass personal portfolio with GSAP ScrollTrigger,",
        "line2": "Lenis frame-locked smooth scroll, and live GitHub metrics.",
        "tags": ["React", "Tailwind CSS", "GSAP", "Lenis"],
        "footer": "poornithayasas.netlify.app",
    },
    {
        "slug": "xnoteai",
        "category": "AI ASSISTANT",
        "status": "LIVE DEMO",
        "status_color": "#34D399",
        "accent": "#C026D3",
        "accent2": "#4F46E5",
        "accent_text": "#E879F9",
        "title": "XnoteAI",
        "line1": "Interactive AI chatbot web app engineered for fast prompts,",
        "line2": "clean conversational threads, and responsive usability.",
        "tags": ["React", "JavaScript", "AI API", "Vercel"],
        "footer": "xnoteai.vercel.app",
    },
    {
        "slug": "net-merge",
        "category": "NETWORKING / GO",
        "status": "OPEN SOURCE",
        "status_color": "#818CF8",
        "accent": "#4F46E5",
        "accent2": "#FF4D4D",
        "accent_text": "#818CF8",
        "title": "net-merge",
        "line1": "Per-connection multi-WAN load balancer combining Wi-Fi,",
        "line2": "Ethernet, mobile data, and phone tethers across platforms.",
        "tags": ["Go", "Networking", "Cross-Platform"],
        "footer": "net-merge.org",
    },
    {
        "slug": "classi-reviews",
        "category": "WEB APPLICATION",
        "status": "LIVE DEMO",
        "status_color": "#34D399",
        "accent": "#FF4D4D",
        "accent2": "#4F46E5",
        "accent_text": "#FF6B6B",
        "title": "Classi-Reviews",
        "line1": "Modern review & discovery platform crafted with structured",
        "line2": "SCSS architecture, responsive layouts, and clean UX.",
        "tags": ["JavaScript", "SCSS", "Responsive UI"],
        "footer": "classireview.vercel.app",
    },
    {
        "slug": "weatherio",
        "category": "LIVE FORECAST APP",
        "status": "LIVE DEMO",
        "status_color": "#34D399",
        "accent": "#C026D3",
        "accent2": "#FF4D4D",
        "accent_text": "#E879F9",
        "title": "Weatherio",
        "line1": "Real-time weather tracker featuring instant city search,",
        "line2": "hourly metrics, and multi-day responsive forecast cards.",
        "tags": ["HTML5", "CSS3", "JavaScript", "API"],
        "footer": "weatherwebio.netlify.app",
    },
    {
        "slug": "qa-automation",
        "category": "QA & TEST AUTOMATION",
        "status": "TEST SUITES",
        "status_color": "#E879F9",
        "accent": "#4F46E5",
        "accent2": "#C026D3",
        "accent_text": "#818CF8",
        "title": "Playwright & Selenium QA",
        "line1": "End-to-end automated testing suites built with Playwright,",
        "line2": "Selenium WebDriver, and TestNG for reliable web releases.",
        "tags": ["Playwright", "Selenium", "TypeScript", "Java"],
        "footer": "github.com/Poornitha-Yasas",
    },
]


def esc(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def build_card(p: dict) -> str:
    slug = p["slug"]
    accent = p["accent"]
    accent2 = p["accent2"]
    accent_text = p.get("accent_text", accent)
    status_color = p["status_color"]

    # Build tech tag pills dynamically with accurate widths
    pills_svg = []
    px = 22
    py = 132
    for tag in p["tags"]:
        tw = max(48, len(tag) * 7 + 18)
        pills_svg.append(
            f'<rect x="{px}" y="{py}" width="{tw}" height="22" rx="6" '
            f'fill="#161626" stroke="#2c2c44" stroke-width="1"/>'
            f'<text x="{px + tw / 2:.1f}" y="{py + 14.5}" text-anchor="middle" '
            f'font-family={FONT_MONO!r} font-size="10.5" fill="#d4d4d8">{esc(tag)}</text>'
        )
        px += tw + 7

    cat_w = max(86, len(p["category"]) * 6.8 + 18)
    status_w = max(76, len(p["status"]) * 6.5 + 24)
    status_x = W - 22 - status_w

    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        "<defs>",
        f'  <linearGradient id="top_{slug}" x1="0" y1="0" x2="{W}" y2="0" gradientUnits="userSpaceOnUse">',
        f'    <stop offset="0%" stop-color="{accent}"/>',
        f'    <stop offset="100%" stop-color="{accent2}"/>',
        "  </linearGradient>",
        f'  <radialGradient id="glow_{slug}" cx="92%" cy="8%" r="65%">',
        f'    <stop offset="0%" stop-color="{accent}" stop-opacity="0.22"/>',
        f'    <stop offset="100%" stop-color="{BG}" stop-opacity="0"/>',
        "  </radialGradient>",
        f'  <linearGradient id="bdr_{slug}" x1="0" y1="0" x2="{W}" y2="{H}" gradientUnits="userSpaceOnUse">',
        f'    <stop offset="0%" stop-color="{accent}" stop-opacity="0.55"/>',
        f'    <stop offset="100%" stop-color="{accent2}" stop-opacity="0.35"/>',
        "  </linearGradient>",
        "</defs>",

        # Card surface + ambient glow + gradient border
        f'<rect width="{W}" height="{H}" rx="12" fill="{BG}"/>',
        f'<rect width="{W}" height="{H}" rx="12" fill="url(#glow_{slug})"/>',
        f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="11.5" fill="none" stroke="url(#bdr_{slug})" stroke-width="1"/>',

        # Top gradient accent bar
        f'<rect x="20" y="0.75" width="{W - 40}" height="2.5" rx="1.25" fill="url(#top_{slug})"/>',

        # Category badge (left)
        f'<rect x="22" y="20" width="{cat_w:.0f}" height="20" rx="10" fill="{PANEL}" stroke="{accent}" stroke-opacity="0.45" stroke-width="1"/>',
        f'<text x="{22 + cat_w / 2:.1f}" y="33.5" text-anchor="middle" font-family={FONT_MONO!r} font-size="9.5" font-weight="bold" fill="{accent_text}">{esc(p["category"])}</text>',

        # Live/Status badge (right)
        f'<rect x="{status_x:.0f}" y="20" width="{status_w:.0f}" height="20" rx="10" fill="{PANEL}" stroke="{status_color}" stroke-opacity="0.4" stroke-width="1"/>',
        f'<circle cx="{status_x + 11:.0f}" cy="30" r="3" fill="{status_color}"/>',
        f'<text x="{status_x + 19:.0f}" y="33.5" font-family={FONT_MONO!r} font-size="9.5" font-weight="bold" fill="{status_color}">{esc(p["status"])}</text>',

        # Title
        f'<text x="22" y="72" font-family={FONT_SANS!r} font-size="21" font-weight="700" fill="#fafafa">{esc(p["title"])}</text>',

        # 2-line description
        f'<text x="22" y="96" font-family={FONT_SANS!r} font-size="12.5" fill="#a1a1aa">{esc(p["line1"])}</text>',
        f'<text x="22" y="114" font-family={FONT_SANS!r} font-size="12.5" fill="#a1a1aa">{esc(p["line2"])}</text>',

        # Tech pills
        "\n".join(pills_svg),

        # Bottom divider + link footer
        f'<line x1="22" y1="166" x2="{W - 22}" y2="166" stroke="#1e1e30" stroke-width="1"/>',
        f'<text x="22" y="183" font-family={FONT_MONO!r} font-size="10.5" fill="#71717a">{esc(p["footer"])}</text>',
        f'<text x="{W - 22}" y="183" text-anchor="end" font-family={FONT_MONO!r} font-size="10.5" font-weight="bold" fill="{accent_text}">VIEW -&gt;</text>',
        "</svg>",
    ])


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for proj in PROJECTS:
        out_path = OUT_DIR / f"{proj['slug']}.svg"
        out_path.write_text(build_card(proj), encoding="utf-8")
        print(f"Saved -> {out_path}")


if __name__ == "__main__":
    main()
