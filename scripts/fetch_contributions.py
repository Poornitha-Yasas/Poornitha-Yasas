"""
fetch_contributions.py — scrape public GitHub contribution calendar for Poornitha-Yasas
  • No API token required — parses the same public HTML GitHub serves on profile pages
  • Extracts exact counts from GitHub's <tool-tip for="..."> tags (plus sr-only / level fallbacks)
  • Works with requests + BeautifulSoup (used in CI) OR Python stdlib fallback locally
  • Writes data/contributions.json with daily records + total, current streak, longest streak, best day

Usage:
  python scripts/fetch_contributions.py
"""

import json
import re
import urllib.request
from datetime import date, timedelta
from pathlib import Path


USERNAME = "Poornitha-Yasas"
URL = f"https://github.com/users/{USERNAME}/contributions"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; poornitha-profile-bot/1.0)"}
TIMEOUT = 20


def fetch_html(url: str) -> str:
    try:
        import requests

        resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        resp.raise_for_status()
        return resp.text
    except ImportError:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return resp.read().decode("utf-8", errors="ignore")


def _extract_count_from_text(text: str) -> int | None:
    if not text:
        return None
    if re.search(r"No\s+contributions?", text, re.IGNORECASE):
        return 0
    m = re.search(r"(\d[\d,]*)\s+contribution", text, re.IGNORECASE)
    if m:
        return int(m.group(1).replace(",", ""))
    return None


def parse_html_bs4(html: str) -> list[dict]:
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "html.parser")

    # Map tooltip text by target cell id (modern GitHub HTML: <tool-tip for="contribution-day-component-...">)
    tooltip_map: dict[str, str] = {}
    for tip in soup.find_all("tool-tip"):
        target = tip.get("for")
        if target:
            tooltip_map[target] = tip.get_text(" ", strip=True)

    cells = soup.find_all("td", class_="ContributionCalendar-day")
    if not cells:
        cells = soup.find_all(attrs={"data-date": True, "data-level": True})

    days = []
    for cell in cells:
        date_str = cell.get("data-date")
        if not date_str:
            continue

        level = int(cell.get("data-level", 0))
        cell_id = cell.get("id", "")

        count = _extract_count_from_text(tooltip_map.get(cell_id, ""))
        if count is None:
            sr_el = cell.find(class_="sr-only") or cell.find("span")
            if sr_el:
                count = _extract_count_from_text(sr_el.get_text(" ", strip=True))
        if count is None:
            count = [0, 2, 5, 8, 10][min(level, 4)] if level > 0 else 0

        days.append({"date": date_str, "level": level, "count": count})

    return sorted(days, key=lambda d: d["date"])


def parse_html_stdlib(html: str) -> list[dict]:
    tooltip_map: dict[str, str] = {}
    for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>(.*?)</tool-tip>', html, re.DOTALL):
        tooltip_map[m.group(1)] = re.sub(r"<[^>]+>", " ", m.group(2)).strip()

    days = []
    for m in re.finditer(r"<td\b[^>]*data-date=\"(\d{4}-\d{2}-\d{2})\"[^>]*>", html):
        tag = m.group(0)
        date_str = m.group(1)

        lvl_m = re.search(r'data-level="(\d+)"', tag)
        level = int(lvl_m.group(1)) if lvl_m else 0

        id_m = re.search(r'id="([^"]+)"', tag)
        cell_id = id_m.group(1) if id_m else ""

        count = _extract_count_from_text(tooltip_map.get(cell_id, ""))
        if count is None:
            count = [0, 2, 5, 8, 10][min(level, 4)] if level > 0 else 0

        days.append({"date": date_str, "level": level, "count": count})

    return sorted(days, key=lambda d: d["date"])


def parse_html(html: str) -> list[dict]:
    try:
        import bs4  # noqa: F401

        return parse_html_bs4(html)
    except ImportError:
        return parse_html_stdlib(html)


def compute_stats(days: list[dict]) -> dict:
    if not days:
        return {
            "total": 0,
            "current_streak": 0,
            "longest_streak": 0,
            "best_day": {"date": "N/A", "count": 0},
        }

    total = sum(d["count"] for d in days)
    best = max(days, key=lambda d: d["count"])

    day_map = {d["date"]: d["count"] for d in days}
    today = date.today()
    cur = today
    if not day_map.get(cur.isoformat(), 0):
        cur -= timedelta(days=1)

    streak = 0
    while day_map.get(cur.isoformat(), 0) > 0:
        streak += 1
        cur -= timedelta(days=1)

    longest = run = 0
    for d in days:
        if d["count"] > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0

    return {
        "total": total,
        "current_streak": streak,
        "longest_streak": longest,
        "best_day": best,
    }


def fetch() -> None:
    print(f"Fetching {URL}...")
    html = fetch_html(URL)
    days = parse_html(html)
    stats = compute_stats(days)

    if not days:
        raise RuntimeError(
            "No contribution data found — GitHub may have changed its HTML structure."
        )

    output = {
        "username": USERNAME,
        "fetched": date.today().isoformat(),
        "days": days,
        **stats,
    }

    Path("data").mkdir(exist_ok=True)
    out_path = Path("data/contributions.json")
    out_path.write_text(json.dumps(output, indent=2), encoding="utf-8")

    print(
        f"Fetched {len(days)} days | "
        f"{stats['total']:,} contributions | "
        f"streak: {stats['current_streak']}d | "
        f"best: {stats['best_day']['count']} on {stats['best_day']['date']}"
    )


if __name__ == "__main__":
    fetch()
