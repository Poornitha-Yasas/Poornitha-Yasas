"""
prep_photo.py — run once whenever you update your portrait photo
  1. Removes the background (uses rembg AI cutout if installed, else OpenCV GrabCut fallback)
  2. Tightly crops around the subject with balanced padding
  3. Enhances facial contrast with CLAHE + gentle highlight lift on foreground only
  4. Composites onto pure black so empty background becomes clean spaces in dark-mode ASCII art
  5. Writes greyscale source-prepped.png

Usage:
  python scripts/prep_photo.py path/to/your-photo.jpg
"""

import io
import sys
from pathlib import Path

import cv2
import numpy as np


def _remove_bg_rembg(src_path: Path) -> tuple[np.ndarray, np.ndarray]:
    from PIL import Image
    from rembg import remove

    print("Removing background with rembg (U2Net)...")
    raw_bytes = src_path.read_bytes()
    no_bg_bytes = remove(raw_bytes)
    rgba = np.array(Image.open(io.BytesIO(no_bg_bytes)).convert("RGBA"))
    bgr = cv2.cvtColor(rgba[:, :, :3], cv2.COLOR_RGB2BGR)
    alpha = rgba[:, :, 3]
    return bgr, alpha


def _remove_bg_grabcut(src_path: Path) -> tuple[np.ndarray, np.ndarray]:
    print("rembg not installed — using OpenCV GrabCut fallback (install rembg for cleanest edges)...")
    bgr = cv2.imread(str(src_path), cv2.IMREAD_COLOR)
    if bgr is None:
        raise FileNotFoundError(f"Could not read image: {src_path}")

    h, w = bgr.shape[:2]
    # Resize very large photos before GrabCut for speed
    scale = min(1.0, 900.0 / max(h, w))
    work = cv2.resize(bgr, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA) if scale < 1.0 else bgr.copy()
    wh, ww = work.shape[:2]

    mask = np.zeros((wh, ww), np.uint8)
    rect = (int(ww * 0.08), int(wh * 0.04), int(ww * 0.84), int(wh * 0.94))
    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    cv2.grabCut(work, mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)

    fg_mask = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    fg_mask = cv2.GaussianBlur(fg_mask, (7, 7), 0)
    if scale < 1.0:
        fg_mask = cv2.resize(fg_mask, (w, h), interpolation=cv2.INTER_LINEAR)
    return bgr, fg_mask


def prep(src: str, out: str = "source-prepped.png") -> None:
    src_path = Path(src)
    if not src_path.exists():
        raise FileNotFoundError(f"Input photo not found: {src_path}")

    try:
        bgr, alpha = _remove_bg_rembg(src_path)
    except ImportError:
        bgr, alpha = _remove_bg_grabcut(src_path)

    # Convert foreground to greyscale and boost local contrast with CLAHE
    grey = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.6, tileGridSize=(8, 8))
    enhanced = clahe.apply(grey)

    # Subtle lift so shadows don't disappear completely against obsidian dark card
    lifted = np.clip((enhanced.astype(np.float32) / 255.0) ** 0.85 * 255.0, 28, 255).astype(np.uint8)

    # Composite onto pure black using alpha matte
    alpha_f = alpha.astype(np.float32) / 255.0
    composited = (lifted.astype(np.float32) * alpha_f).astype(np.uint8)

    # Auto-crop around the subject with balanced padding
    ys, xs = np.where(alpha > 20)
    if len(xs) > 0 and len(ys) > 0:
        x0, x1 = int(xs.min()), int(xs.max())
        y0, y1 = int(ys.min()), int(ys.max())
        pad_x = max(8, int((x1 - x0) * 0.08))
        pad_y = max(8, int((y1 - y0) * 0.06))
        h, w = composited.shape
        x0 = max(0, x0 - pad_x)
        x1 = min(w, x1 + pad_x)
        y0 = max(0, y0 - pad_y)
        y1 = min(h, y1 + pad_y)
        composited = composited[y0:y1, x0:x1]

    # Normalize aspect ratio gently toward ~1:1 (square-ish portrait) so it matches info-card height
    ch, cw = composited.shape
    target_ratio = 0.96  # height / width
    if ch / max(cw, 1) > 1.25:
        # Tall photo: keep upper head & shoulders
        new_h = int(cw * 1.15)
        composited = composited[:new_h, :]
    elif ch / max(cw, 1) < 0.72:
        # Very wide photo: pad top/bottom cleanly with black
        new_h = int(cw * target_ratio)
        pad_top = (new_h - ch) // 2
        pad_bot = new_h - ch - pad_top
        composited = cv2.copyMakeBorder(composited, pad_top, pad_bot, 0, 0, cv2.BORDER_CONSTANT, value=0)

    cv2.imwrite(out, composited)
    print(f"Saved prepped portrait -> {out} ({composited.shape[1]}x{composited.shape[0]}px)")


if __name__ == "__main__":
    src_arg = sys.argv[1] if len(sys.argv) > 1 else "hero.png"
    prep(src_arg)
