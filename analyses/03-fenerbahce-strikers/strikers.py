"""Fenerbahçe strikers: goals vs non-penalty xG, Süper Lig 2026-27 (first 16 rounds).

Data: FotMob player match stats (collected 19 Dec 2026). Penalties are excluded from xG and goals
(Muriqi's two league penalties were both saved).
Usage: python strikers.py [--lang en|tr] [--out DIR]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from halfspace import style as s  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

# (player key, period key, minutes, non-penalty xG, non-penalty goals)
ROWS = [("muriqi", "first6", 325, 3.92, 6), ("muriqi", "last10", 520, 4.17, 2), ("lukaku", "all14", 568, 2.58, 1)]

TEXT = {
    "en": dict(title="Where are the goals?", sub="Fenerbahçe · Süper Lig 2026-27 · 16 rounds",
               cards=[("2", "Muriqi goals in his last 10 matches", s.TXT),
                      ("4.17", "Non-penalty xG in those 10 matches", s.NEON),
                      ("2", "Muriqi penalties saved", s.TXT)],
               chart="Goals vs non-penalty xG", muriqi="Muriqi", lukaku="Lukaku",
               first6="First 6 matches · {m} min", last10="Last 10 matches · {m} min", all14="14 matches · {m} min",
               xg="{v:.2f} xG", goals="{v} goals", goal="{v} goal"),
    "tr": dict(title="Goller nerede?", sub="Fenerbahçe · Süper Lig 2026-27 · 16 hafta",
               cards=[("2", "Vedat'ın son 10 maçta golü", s.TXT),
                      ("4.17", "Aynı 10 maçta penaltısız xG", s.NEON),
                      ("2", "Kurtarılan Vedat penaltısı", s.TXT)],
               chart="Gol ve penaltısız xG", muriqi="Vedat", lukaku="Lukaku",
               first6="İlk 6 maç · {m} dk", last10="Son 10 maç · {m} dk", all14="14 maç · {m} dk",
               xg="{v:.2f} xG", goals="{v} gol", goal="{v} gol"),
}


def main():
    args = s.cli(__doc__.splitlines()[0])
    t = TEXT[args.lang]
    s.setup_fonts()
    xg_c, goal_c = s.NEUTRAL_BAR, s.SERIES[0]
    fig = plt.figure(figsize=(16, 9), dpi=100, facecolor=s.BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1600)
    ax.set_ylim(900, 0)
    ax.axis("off")

    def T(x, y, txt, px, c=s.TXT, w="normal", ha="left"):
        ax.text(x, y, txt, fontsize=px * 0.75, color=c, weight=w, ha=ha, va="top")

    s.add_logo(fig)
    ax.add_patch(Rectangle((40, 54), 528, 792, color=s.PANEL, lw=0))
    T(80, 102, t["title"], 44, w="bold")
    T(80, 177, t["sub"], 20.8, s.MUT)
    for y, (v, label, c) in zip((270, 450, 630), t["cards"]):
        T(80, y, v, 64, c, "bold")
        T(80, y + 84, label, 19.4, s.MUT)

    T(640, 120, t["chart"], 26, w="bold")
    x0, scale, top, gap = 900, 560 / 6.0, 250, 190
    for i, (player, period, minutes, xg, goals) in enumerate(ROWS):
        y = top + i * gap
        T(x0 - 24, y + 4, t[player], 20, s.TXT, "bold", "right")
        T(x0 - 24, y + 36, t[period].format(m=minutes), 15.5, s.MUT, ha="right")
        ax.add_patch(Rectangle((x0, y), xg * scale, 34, color=xg_c, lw=0))
        T(x0 + xg * scale + 12, y + 5, t["xg"].format(v=xg), 17, s.MUT)
        ax.add_patch(Rectangle((x0, y + 44), goals * scale, 34, color=goal_c, lw=0))
        T(x0 + goals * scale + 12, y + 49, t["goal" if goals == 1 else "goals"].format(v=goals), 17, s.TXT, "bold")
    T(1560, 862, s.signature("FotMob", args.lang), 15.3, s.MUT, ha="right")

    out = s.out_dir(__file__, args) / f"fenerbahce_strikers_{args.lang}.png"
    fig.savefig(out, facecolor=s.BG)
    print(out)


if __name__ == "__main__":
    main()
