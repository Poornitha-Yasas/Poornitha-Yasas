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
        "slug": "xnoteai",
        "category": "AI ASSISTANT",
        "status": "LIVE DEMO",
        "status_color": "#34D399",
        "accent": "#FF4D4D",
        "accent2": "#C026D3",
        "accent_text": "#FF6B6B",
        "title": "XnoteAI",
        "line1": "AI chat web app powered by Google Gemini & Appwrite auth,",
        "line2": "with Markdown, dark/light themes, and Framer Motion UI.",
        "tags": ["React", "Tailwind CSS", "Gemini AI", "Appwrite"],
        "footer": "xnoteai.vercel.app",
    },
    {
        "slug": "classi-reviews",
        "category": "AI RESEARCH WEB",
        "status": "LIVE DEMO",
        "status_color": "#34D399",
        "accent": "#C026D3",
        "accent2": "#4F46E5",
        "accent_text": "#E879F9",
        "title": "ClassiReview",
        "line1": "Sri Lankan cinema AI research showcase built with React,",
        "line2": "Vite 6, Tailwind CSS, GSAP ScrollTrigger, and Lenis.",
        "tags": ["React", "Vite", "Tailwind", "GSAP", "Lenis"],
        "footer": "classireview.vercel.app",
    },
    {
        "slug": "veterinary-system",
        "category": "FULL-STACK WEB",
        "status": "OPEN SOURCE",
        "status_color": "#818CF8",
        "accent": "#4F46E5",
        "accent2": "#FF4D4D",
        "accent_text": "#818CF8",
        "title": "Vet Hospital System",
        "line1": "Veterinary hospital management platform for pet records,",
        "line2": "clinic workflows, and care with React, MUI & Node.js.",
        "tags": ["React", "Node.js", "Material UI", "Bootstrap"],
        "footer": "Poornitha-Yasas/Veterinary_System_Webapp",
    },
    {
        "slug": "food-review",
        "category": "FULL-STACK APP",
        "status": "OPEN SOURCE",
        "status_color": "#818CF8",
        "accent": "#FF4D4D",
        "accent2": "#4F46E5",
        "accent_text": "#FF6B6B",
        "title": "Food Review Web App",
        "line1": "Full-stack food review & rating platform powered by a",
        "line2": "Spring Boot Java backend and TypeScript Angular frontend.",
        "tags": ["Spring Boot", "Java", "Angular", "TypeScript"],
        "footer": "Poornitha-Yasas/Food-Review-Web-Application",
    },
    {
        "slug": "car-rental",
        "category": "ANDROID MOBILE",
        "status": "OPEN SOURCE",
        "status_color": "#818CF8",
        "accent": "#C026D3",
        "accent2": "#FF4D4D",
        "accent_text": "#E879F9",
        "title": "Car Rental System",
        "line1": "Native Android car rental application built with Java,",
        "line2": "Android Studio, and Firebase for real-time car bookings.",
        "tags": ["Java", "Android", "Firebase", "Gradle"],
        "footer": "Poornitha-Yasas/Car-Rental-System",
    },
    {
        "slug": "weatherio",
        "category": "FORECAST WEB APP",
        "status": "OPEN SOURCE",
        "status_color": "#E879F9",
        "accent": "#4F46E5",
        "accent2": "#C026D3",
        "accent_text": "#818CF8",
        "title": "Weatherio",
        "line1": "Real-time weather tracker featuring instant city search,",
        "line2": "hourly metrics, and multi-day responsive forecast cards.",
        "tags": ["HTML5", "CSS3", "JavaScript", "Weather API"],
        "footer": "Poornitha-Yasas/weatherio",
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
    expected = {f"{proj['slug']}.svg" for proj in PROJECTS}
    for old_svg in OUT_DIR.glob("*.svg"):
        if old_svg.name not in expected:
            old_svg.unlink()
            print(f"Removed stale -> {old_svg}")
    for proj in PROJECTS:
        out_path = OUT_DIR / f"{proj['slug']}.svg"
        out_path.write_text(build_card(proj), encoding="utf-8")
        print(f"Saved -> {out_path}")


if __name__ == "__main__":
    main()
