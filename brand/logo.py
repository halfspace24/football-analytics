"""Draw the Half Space icon: a pitch split into five vertical lanes, the two half-spaces highlighted.

Usage: python logo.py [--out DIR]   (default: brand/assets)
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from halfspace import style as s  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle  # noqa: E402


def draw(with_text: bool, out: Path) -> None:
    fig = plt.figure(figsize=(10, 10), dpi=72, facecolor=s.BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    w, h = 40, 52
    x0, y0 = 50 - w / 2, (30 if with_text else 24)
    lane = w / 5
    for i in (1, 3):  # the two half-spaces
        ax.add_patch(Rectangle((x0 + i * lane, y0), lane, h, fc=s.NEON, ec="none", alpha=0.95))
    for i in (1, 2, 3, 4):
        ax.plot([x0 + i * lane] * 2, [y0, y0 + h], color=s.LINE, lw=1.2, alpha=0.35)
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0,rounding_size=1.5", fc="none", ec=s.LINE, lw=4))
    ax.plot([x0, x0 + w], [y0 + h / 2] * 2, color=s.LINE, lw=3)
    ax.add_patch(Circle((50, y0 + h / 2), 6, fc="none", ec=s.LINE, lw=3))
    for yy, up in ((y0, True), (y0 + h, False)):
        ax.add_patch(Rectangle((39, yy if up else yy - 8), 22, 8, fc="none", ec=s.LINE, lw=3))
    ax.add_patch(Circle((x0 + 3.5 * lane, y0 + h * 0.75), 1.7, fc=s.PINK, ec="none"))  # the ball, in the right half-space
    if with_text:
        ax.text(50, 19, "HALF SPACE", ha="center", va="center", color="white", fontsize=50, weight="bold")
    fig.savefig(out, dpi=72, facecolor=s.BG)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", type=Path, default=s.ASSETS)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    s.setup_fonts()
    draw(True, a.out / "halfspace_profil.png")
    draw(False, a.out / "halfspace_ikon.png")
