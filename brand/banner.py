"""Draw the X (Twitter) header banner.

Usage: python banner.py [--lang en|tr] [--out DIR]   (default: brand/assets)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from halfspace import style as s  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

TAGLINE = {"en": "Football analysis with data", "tr": "Veriyle futbol analizi"}


def banner(W, H, out, tagline, icon_x, text_x, mark_w):
    """Wordmark, tagline and handle on the left, the vertical icon on the right (matches the Canva header)."""
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=s.BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.set_aspect("equal")
    ax.axis("off")
    ih = H * 0.78
    s.draw_icon(ax, x0=icon_x, y0=(H - ih) / 2, w=ih / 1.3, h=ih, lw=3 if H > 300 else 2)
    mark = s.wordmark()
    mh = mark_w * mark.shape[0] / mark.shape[1]
    ma = fig.add_axes([text_x / W, 1 - (H * 0.14 + mh) / H, mark_w / W, mh / H])
    ma.axis("off")
    ma.imshow(mark)
    fs = H / 500 * 30
    ax.text(text_x, H * 0.32, tagline, color=s.TXT, fontsize=fs, weight="bold", va="center")
    ax.text(text_x, H * 0.19, s.HANDLE, color=s.NEON, fontsize=fs * 0.85, va="center")
    fig.savefig(out, facecolor=s.BG)


if __name__ == "__main__":
    args = s.cli(__doc__.splitlines()[0])
    out = args.out or s.ASSETS
    out.mkdir(parents=True, exist_ok=True)
    s.setup_fonts()
    sfx = "" if args.lang == "tr" else "_en"
    banner(1500, 500, out / f"halfspace_x_kapak{sfx}.png", TAGLINE[args.lang], icon_x=1062, text_x=515, mark_w=475)
