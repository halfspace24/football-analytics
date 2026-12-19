"""Draw the X (Twitter) header and Substack header banners.

Usage: python banner.py [--lang en|tr] [--out DIR]   (default: brand/assets)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from halfspace import style as s  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle  # noqa: E402

TAGLINE = {"en": "Football analysis with data", "tr": "Veriyle futbol analizi"}


def banner(W, H, out, px, pw, tx, title_fs, tag_fs, tagline):
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100, facecolor=s.BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    ph = H * 0.72
    py = (H - ph) / 2
    lane = ph / 5
    for i in (1, 3):  # horizontal pitch: the half-spaces are horizontal bands
        ax.add_patch(Rectangle((px, py + i * lane), pw, lane, fc=s.NEON, ec="none", alpha=0.9))
    lw = 2.2 if H < 300 else 3
    ax.add_patch(FancyBboxPatch((px, py), pw, ph, boxstyle=f"round,pad=0,rounding_size={ph * 0.03}", fc="none",
                                ec=s.LINE, lw=lw))
    ax.plot([px + pw / 2] * 2, [py, py + ph], color=s.LINE, lw=lw)
    ax.add_patch(Circle((px + pw / 2, py + ph / 2), ph * 0.17, fc="none", ec=s.LINE, lw=lw))
    bw, bh = pw * 0.13, ph * 0.56
    ax.add_patch(Rectangle((px, py + (ph - bh) / 2), bw, bh, fc="none", ec=s.LINE, lw=lw))
    ax.add_patch(Rectangle((px + pw - bw, py + (ph - bh) / 2), bw, bh, fc="none", ec=s.LINE, lw=lw))
    ax.add_patch(Circle((px + pw * 0.75, py + 1.5 * lane), ph * 0.035, fc=s.PINK, ec="none"))
    ax.text(tx, H * 0.58, "HALF SPACE", color="white", fontsize=title_fs, weight="bold", va="center")
    ax.text(tx, H * 0.36, tagline, color=s.MUT, fontsize=tag_fs, va="center")
    ax.text(tx, H * 0.22, s.HANDLE, color=s.NEON, fontsize=tag_fs * 0.85, va="center", weight="medium")
    fig.savefig(out, facecolor=s.BG)


if __name__ == "__main__":
    args = s.cli(__doc__.splitlines()[0])
    out = args.out or s.ASSETS
    out.mkdir(parents=True, exist_ok=True)
    s.setup_fonts()
    sfx = "" if args.lang == "tr" else "_en"
    banner(1500, 500, out / f"halfspace_x_kapak{sfx}.png", px=920, pw=520, tx=340, title_fs=58, tag_fs=24,
           tagline=TAGLINE[args.lang])
    banner(1100, 220, out / f"halfspace_substack_baslik{sfx}.png", px=40, pw=230, tx=310, title_fs=46, tag_fs=17,
           tagline=TAGLINE[args.lang])
