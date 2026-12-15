# Setup Guide — Animated GitHub Profile (`Poornitha-Yasas`)

This repository drives the animated GitHub profile rendered at **https://github.com/Poornitha-Yasas**.

---

## How Everything Fits Together

| File / Script | What It Does |
|---|---|
| `scripts/prep_photo.py` | Removes background (`rembg` AI cutout or OpenCV fallback), enhances contrast (CLAHE), and writes `source-prepped.png` |
| `scripts/make_ascii_svg.py` | Converts `source-prepped.png` into animated `ascii-portrait.svg` (or `--emblem` for the brand monogram) |
| `scripts/make_info_card.py` | Generates the animated Neofetch terminal card `info-card.svg` |
| `scripts/fetch_contributions.py` | Scrapes your public GitHub contribution calendar into `data/contributions.json` (no API token required) |
| `scripts/render_heatmap_svg.py` | Renders the animated obsidian + brand-gradient `contrib-heatmap.svg` |
| `scripts/make_project_cards.py` | Generates the 6 obsidian-glass SVG project cards inside `assets/cards/` |
| `.github/workflows/update-profile-art.yml` | Runs every 6 hours (at `:17`) and on pushes to `main` to auto-refresh `contrib-heatmap.svg` |

---

## Turning Your Photo Into the Animated ASCII Portrait

1. Drop your portrait photo into this folder (e.g., `hero.png` or `photo.jpg`).
2. *(Optional, recommended for cleanest hair/edge cutouts)* Install `rembg` in a virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r scripts/requirements.txt
   ```
   > Without `rembg`, `prep_photo.py` still works automatically using OpenCV GrabCut.
3. Run the two portrait scripts:
   ```powershell
   python scripts/prep_photo.py hero.png
   python scripts/make_ascii_svg.py
   ```
   - Want more or less ASCII detail? Adjust `COLS` (default `68`) in `scripts/make_ascii_svg.py`.
   - Want the inverted look instead? Pass `--invert`.

---

## Regenerating Any Other Asset

```powershell
# Update Neofetch terminal card (edit FIELDS in scripts/make_info_card.py first)
python scripts/make_info_card.py

# Update featured project cards (edit PROJECTS in scripts/make_project_cards.py first)
python scripts/make_project_cards.py

# Refresh live contribution heatmap manually
python scripts/fetch_contributions.py
python scripts/render_heatmap_svg.py
```

---

## Pushing Live & Enabling Daily Auto-Refresh

1. Commit and push to `main`:
   ```powershell
   git add .
   git commit -m "feat: add animated obsidian GitHub profile"
   git push origin main
   ```
2. On GitHub, open **Actions** → **Refresh contribution heatmap** → click **Run workflow** once to confirm the daily bot has write permissions and updates `contrib-heatmap.svg` automatically.
   - If the workflow gets a permissions error, check **Repo Settings → Actions → General → Workflow permissions** and ensure **Read and write permissions** is enabled.
