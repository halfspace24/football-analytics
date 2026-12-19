"""Draw the Half Space icon (pitch in five lanes, half-spaces highlighted, H crossbar) and the stacked logo.

Usage: python logo.py [--out DIR]   (default: brand/assets)
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from halfspace import style as s  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402


def icon(out: Path, bg=s.BG) -> None:
    fig = plt.figure(figsize=(7.2, 7.2), dpi=100, facecolor=bg)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    s.draw_icon(ax, x0=30, y0=24, w=40, h=52, lw=3)
    fig.savefig(out, facecolor=bg)


def stacked(out: Path) -> None:
    fig = plt.figure(figsize=(7.2, 7.2), dpi=100, facecolor=s.BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    s.draw_icon(ax, x0=30, y0=40, w=40, h=52, lw=3)
    mark = s.wordmark()
    mw = 0.52
    mh = mw * mark.shape[0] / mark.shape[1]
    ma = fig.add_axes([(1 - mw) / 2, 0.06, mw, mh])
    ma.axis("off")
    ma.imshow(mark)
    fig.savefig(out, facecolor=s.BG)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", type=Path, default=s.ASSETS)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    icon(a.out / "halfspace_ikon.png")
    stacked(a.out / "halfspace_profil.png")
