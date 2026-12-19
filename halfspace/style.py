"""Brand palette, font loading, paths and small helpers shared by every analysis.

Configuration (all optional):
    HALFSPACE_FONT_DIR  folder with DMSans-400/500/700.ttf   (default: <repo>/fonts)
    HALFSPACE_DATA_DIR  folder for downloaded raw data       (default: <repo>/data)
"""
from __future__ import annotations

import argparse
import os
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[1]
FONT_DIR = Path(os.environ.get("HALFSPACE_FONT_DIR", REPO_ROOT / "fonts"))
DATA_DIR = Path(os.environ.get("HALFSPACE_DATA_DIR", REPO_ROOT / "data"))
ASSETS = REPO_ROOT / "brand" / "assets"
LOGO = ASSETS / "halfspace_logo.png"
ICON = ASSETS / "halfspace_ikon.png"

# Brand colours
BG = "#2a0030"      # background
PANEL = "#37003c"   # card / panel
TXT = "#ffffff"     # primary text
MUT = "#c9b3cc"     # secondary text, axes
GRID = "#4a1a50"    # gridlines
NEON = "#00ff85"    # highlight only
PINK = "#ff2882"    # highlight only
LINE = "#e8dcea"    # pitch / logo lines
# Data series, in this order (checked for colour-blind safety)
SERIES = ["#00b864", "#e040fb", "#c98a00"]
NEUTRAL_BAR = "#6a4372"
# Fenerbahçe theme (team analyses may use club colours)
FB = dict(BG="#0b1a3c", PANEL="#13285e", BAR="#3d5287", ACCENT="#ffe600", MUT="#b9c6e4")
# Score colours
WIN, DRAW, LOSS = "#00ff85", "#ffffff", "#ff4d4d"

HANDLE = "@HalfSpace24"


def setup_fonts() -> None:
    """Register DM Sans if available; fall back to the matplotlib default otherwise."""
    fonts = sorted(FONT_DIR.glob("DMSans-*.ttf"))
    if not fonts:
        warnings.warn(
            f"DM Sans not found in {FONT_DIR}. Figures will use the default font. "
            "See fonts/README.md.",
            stacklevel=2,
        )
        return
    for f in fonts:
        fm.fontManager.addfont(str(f))
    plt.rcParams["font.family"] = "DM Sans"


def cli(description: str) -> argparse.Namespace:
    """Common command line: --lang en|tr and --out <folder>."""
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--lang", choices=["en", "tr"], default="en", help="figure language")
    p.add_argument("--out", type=Path, default=None, help="output folder (default: ./figures next to the script)")
    return p.parse_args()


def out_dir(script: str, args: argparse.Namespace) -> Path:
    d = args.out or Path(script).resolve().parent / "figures"
    d.mkdir(parents=True, exist_ok=True)
    return d


def signature(source: str, lang: str) -> str:
    return f"{'Data' if lang == 'en' else 'Veri'}: {source} · {HANDLE}"


def draw_icon(ax, x0=0.0, y0=0.0, w=1.0, h=1.3, lw=1.5) -> None:
    """Vector Half Space icon: a pitch in five lanes, half-spaces in neon, an H crossbar and the ball."""
    from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

    lane = w / 5
    for i in (1, 3):  # the two half-spaces
        ax.add_patch(Rectangle((x0 + i * lane, y0), lane, h, fc=NEON, ec="none"))
    cx, cy, r = x0 + w / 2, y0 + h / 2, w * 0.15
    clip = Circle((cx, cy), r, transform=ax.transData)
    bar = Rectangle((x0 + lane, cy - lane * 0.45), 3 * lane, lane * 0.9, fc=NEON, ec="none")
    ax.add_patch(bar)
    bar.set_clip_path(clip)  # H crossbar, only inside the centre circle
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle=f"round,pad=0,rounding_size={w * 0.03}",
                                fc="none", ec=LINE, lw=lw))
    ax.plot([x0, x0 + w], [cy, cy], color=LINE, lw=lw)
    ax.add_patch(Circle((cx, cy), r, fc="none", ec=LINE, lw=lw))
    bh = h * 0.155
    for yy in (y0, y0 + h - bh):  # penalty boxes span the half-spaces
        ax.add_patch(Rectangle((x0 + lane, yy), 3 * lane, bh, fc="none", ec=LINE, lw=lw))
    ax.add_patch(Circle((x0 + 3.5 * lane, y0 + h * 0.76), w * 0.045, fc=PINK, ec="none"))


def wordmark(bg=BG):
    """HALF SPACE / FUTBOL wordmark cropped from the logo image, with a transparent background."""
    import numpy as np

    img = plt.imread(LOGO)[250:460, 115:605, :3].astype(float)
    base = np.array([int(BG[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    a = np.clip(np.abs(img - base).max(axis=2) / 0.75, 0, 1)
    rgb = np.where(a[..., None] > 0, (img - (1 - a[..., None]) * base) / np.maximum(a[..., None], 1e-6), 0)
    return np.dstack([np.clip(rgb, 0, 1), a])


def add_logo(fig, right=1570 / 1600, top=1 - 28 / 900, height=72 / 900) -> None:
    """Icon + wordmark lock-up in the top-right corner (transparent, works on any background)."""
    W, H = fig.get_size_inches()
    icon_w = height * H / W * (1 / 1.3)
    mark = wordmark()
    mark_h = height * 0.78
    mark_w = mark_h * H / W * mark.shape[1] / mark.shape[0]
    gap = icon_w * 0.35
    x = right - mark_w - gap - icon_w
    ia = fig.add_axes([x, top - height, icon_w, height])
    ia.set_xlim(0, 1)
    ia.set_ylim(0, 1.3)
    ia.axis("off")
    draw_icon(ia, lw=1.4)
    ma = fig.add_axes([x + icon_w + gap, top - height + (height - mark_h) / 2, mark_w, mark_h])
    ma.axis("off")
    ma.imshow(mark)
