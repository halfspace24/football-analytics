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


def add_logo(fig, rect=(1400 / 1600, 1 - 92 / 900, 170 / 1600, 62 / 900)) -> None:
    """Place the cropped HALF SPACE FUTBOL wordmark (top right by default)."""
    ax = fig.add_axes(rect)
    ax.axis("off")
    ax.imshow(plt.imread(LOGO)[250:460, 115:605])
