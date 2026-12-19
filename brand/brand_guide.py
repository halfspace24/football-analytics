"""Render the one-page brand guide (palette, data series, typography, sample chart).

Usage: python brand_guide.py [--lang en|tr] [--out DIR]   (default: brand/assets)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from halfspace import style as s  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

TEXT = {
    "en": dict(sub="Brand guide · @HalfSpace24", brand="Brand colours",
               names=[("Night Purple", "background"), ("Panel Purple", "card / panel"), ("Neon Green", "logo, accent line"),
                      ("Neon Pink", "logo ball, accent"), ("White", "titles, text"), ("Lilac Grey", "secondary text, axes")],
               series="Chart series (use in this order)",
               series_note="Checked for colour blindness. Neon tones are for highlights only, never for data.",
               series_names=["1 · Pitch Green", "2 · Magenta", "3 · Amber", "Gridline"],
               font="Typeface: DM Sans", h1="Title · Bold", h2="Subtitle · Medium",
               body="Body text and labels · Regular · 0123456789 82.5%",
               sample="Sample chart style", sample_note="Thin bars, direct labels, quiet grid",
               teams=["Team A", "Team B", "Team C", "Team D"], sig="Data: source · @HalfSpace24",
               file="halfspace_brand_guide.png"),
    "tr": dict(sub="Marka kılavuzu · @HalfSpace24", brand="Marka renkleri",
               names=[("Gece Moru", "zemin"), ("Panel Moru", "kart / panel"), ("Neon Yeşil", "logo, vurgu çizgisi"),
                      ("Neon Pembe", "logo topu, vurgu"), ("Beyaz", "başlık, metin"), ("Lila Gri", "alt metin, eksen")],
               series="Grafik serileri (bu sırayla kullan)",
               series_note="Renk körlüğü testinden geçti. Neon tonlar veri için değil, sadece vurgu için.",
               series_names=["1 · Saha Yeşili", "2 · Magenta", "3 · Kehribar", "Izgara çizgisi"],
               font="Yazı tipi: DM Sans", h1="Başlık · Bold", h2="Alt başlık · Medium",
               body="Gövde metni ve etiketler · Regular · 0123456789 %82.5",
               sample="Örnek grafik stili", sample_note="İnce çubuklar, doğrudan etiket, sade ızgara",
               teams=["Takım A", "Takım B", "Takım C", "Takım D"], sig="Veri: kaynak · @HalfSpace24",
               file="halfspace_marka_kilavuzu.png"),
}


def main():
    args = s.cli(__doc__.splitlines()[0])
    t = TEXT[args.lang]
    s.setup_fonts()
    fig = plt.figure(figsize=(16, 10), dpi=100, facecolor=s.BG)

    def T(x, y, txt, **k):
        fig.text(x, y, txt, **k)

    def box(x, y, w, h, fc, ec="none"):
        fig.patches.append(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.008",
                                          transform=fig.transFigure, fc=fc, ec=ec, lw=1.5))

    T(0.04, 0.91, "HALF SPACE", color=s.TXT, fontsize=40, weight="bold")
    T(0.04, 0.875, t["sub"], color=s.MUT, fontsize=15)
    fig.add_artist(plt.Line2D([0.04, 0.09], [0.855, 0.855], transform=fig.transFigure, color=s.NEON, lw=4,
                              solid_capstyle="round"))
    lx = fig.add_axes([0.73, 0.60, 0.23, 0.37])
    lx.axis("off")
    lx.set_zorder(5)
    lx.imshow(plt.imread(s.ICON))

    T(0.04, 0.79, t["brand"], color=s.TXT, fontsize=18, weight="bold")
    x = 0.04
    for hx, (name, role) in zip([s.BG, s.PANEL, s.NEON, s.PINK, s.TXT, s.MUT], t["names"]):
        box(x, 0.63, 0.105, 0.13, hx, ec="#5a2a60" if hx == s.BG else "none")
        T(x, 0.60, name, color=s.TXT, fontsize=13, weight="bold")
        T(x, 0.578, hx.upper(), color=s.MUT, fontsize=12)
        T(x, 0.556, role, color=s.MUT, fontsize=11)
        x += 0.115

    T(0.04, 0.49, t["series"], color=s.TXT, fontsize=18, weight="bold")
    T(0.04, 0.465, t["series_note"], color=s.MUT, fontsize=11.5)
    x = 0.04
    for hx, name in zip(s.SERIES + [s.GRID], t["series_names"]):
        box(x, 0.35, 0.105, 0.09, hx)
        T(x, 0.32, name, color=s.TXT, fontsize=13, weight="bold")
        T(x, 0.298, hx.upper(), color=s.MUT, fontsize=12)
        x += 0.115

    T(0.04, 0.22, t["font"], color=s.TXT, fontsize=18, weight="bold")
    T(0.04, 0.14, t["h1"], color=s.TXT, fontsize=30, weight="bold")
    T(0.04, 0.09, t["h2"], color=s.TXT, fontsize=20, weight="medium")
    T(0.04, 0.05, t["body"], color=s.MUT, fontsize=14)

    box(0.53, 0.06, 0.43, 0.48, s.PANEL)
    T(0.555, 0.495, t["sample"], color=s.TXT, fontsize=16, weight="bold")
    T(0.555, 0.468, t["sample_note"], color=s.MUT, fontsize=11.5)
    ax = fig.add_axes([0.62, 0.14, 0.31, 0.29])
    ax.set_facecolor(s.PANEL)
    ax.set_zorder(5)
    for i, (v, w) in enumerate(zip([9, 7, 5, 3], [1, 0, 2, 2])):
        y = 3 - i
        ax.barh(y, v, height=0.55, color=s.SERIES[0], edgecolor=s.PANEL, lw=2)
        if w:
            ax.barh(y, w, left=v, height=0.55, color=s.SERIES[1], edgecolor=s.PANEL, lw=2)
        ax.text(v + w + 0.2, y, str(v), va="center", color=s.TXT, fontsize=12, weight="bold")
    ax.set_yticks(range(4))
    ax.set_yticklabels(t["teams"][::-1])
    ax.tick_params(colors=s.MUT, length=0, labelsize=12)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.grid(axis="x", color=s.GRID)
    ax.set_axisbelow(True)
    ax.set_xlim(0, 11)
    T(0.955, 0.072, t["sig"], color=s.MUT, fontsize=10, ha="right")

    out = args.out or s.ASSETS
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / t["file"], facecolor=s.BG)


if __name__ == "__main__":
    main()
