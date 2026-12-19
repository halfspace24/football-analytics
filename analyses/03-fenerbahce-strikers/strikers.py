"""Fenerbahçe strikers: goals vs non-penalty xG, Süper Lig 2026-27 (first 16 rounds).

Data: FotMob match pages, Süper Lig matchweeks 1-16 (snapshot/strikers_matches.csv,
built by build_snapshot.py). Penalties are excluded from xG and goals
(Muriqi did not score either of his two league penalties).
Usage: python strikers.py [--lang en|tr] [--out DIR]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from halfspace import style as s  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

import pandas as pd  # noqa: E402

SNAPSHOT = Path(__file__).resolve().parent / "snapshot"
FIRST_N = 6  # Muriqi's season is split after his first 6 league appearances


APPS = pd.read_csv(SNAPSHOT / "strikers_matches.csv").sort_values("date")
MU, LU = APPS[APPS.player == "muriqi"], APPS[APPS.player == "lukaku"]
# (player key, period key, minutes, non-penalty xG, non-penalty goals)
ROWS = [(p, k, int(g.minutes.sum()), round(g.np_xg.sum(), 2), int(g.np_goals.sum()))
        for p, k, g in (("muriqi", "first6", MU.head(FIRST_N)), ("muriqi", "last10", MU.iloc[FIRST_N:]),
                        ("lukaku", "all14", LU))]
MU_LAST = ROWS[1]
MU_PENS_MISSED = int((MU.penalties - MU.penalty_goals).sum())

TEXT = {
    "en": dict(title="Where are the goals?", sub="Fenerbahçe · Süper Lig 2026-27",
               cards=[(f"{MU_LAST[4]}", "Muriqi's goals in his\nlast 10 matches", False),
                      (f"{MU_LAST[3]:.2f}", "Non-penalty xG in\nthe same 10 matches", True),
                      (f"{MU_PENS_MISSED}", "Penalties Muriqi\nmissed", False)],
               chart="Goals vs non-penalty xG", chart_sub="Muriqi and Lukaku · Süper Lig 2026-27",
               muriqi="Muriqi", lukaku="Lukaku",
               first6="First 6 matches · {m} min", last10="Last 10 matches · {m} min", all14="14 matches · {m} min",
               xg="{v:.2f} xG", goals="{v} goals", goal="{v} goal"),
    "tr": dict(title="Goller nerede?", sub="Fenerbahçe · Süper Lig 2026-27",
               cards=[(f"{MU_LAST[4]}", "Vedat'ın son 10 maçtaki\ngol sayısı", False),
                      (f"{MU_LAST[3]:.2f}", "Aynı 10 maçta\npenaltısız xG", True),
                      (f"{MU_PENS_MISSED}", "Vedat'ın yararlanamadığı\npenaltı pozisyonu", False)],
               chart="Gol ve penaltısız xG", chart_sub="Vedat ve Lukaku · Süper Lig 2026-27",
               muriqi="Vedat", lukaku="Lukaku",
               first6="İlk 6 maç · {m} dk", last10="Son 10 maç · {m} dk", all14="14 maç · {m} dk",
               xg="{v:.2f} xG", goals="{v} gol", goal="{v} gol"),
}


def main():
    args = s.cli(__doc__.splitlines()[0])
    t = TEXT[args.lang]
    s.setup_fonts()
    c = s.FB  # club colours: navy and yellow
    fig = plt.figure(figsize=(16, 9), dpi=100, facecolor=c["BG"])
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1600)
    ax.set_ylim(900, 0)
    ax.axis("off")

    def T(x, y, txt, px, col=s.TXT, w="normal", ha="left", ls=1.15):
        ax.text(x, y, txt, fontsize=px * 0.75, color=col, weight=w, ha=ha, va="top", linespacing=ls)

    s.add_logo(fig)
    ax.add_patch(Rectangle((40, 54), 528, 792, color=c["PANEL"], lw=0))
    T(80, 96, t["title"], 58, w="bold")
    T(80, 182, t["sub"], 22, c["MUT"])
    for y, (v, label, hl) in zip((265, 465, 665), t["cards"]):
        T(80, y, v, 84, c["ACCENT"] if hl else s.TXT, "bold")
        T(80, y + 112, label, 21, c["MUT"])

    T(640, 70, t["chart"], 34, w="bold")
    T(640, 118, t["chart_sub"], 20, c["MUT"])
    x0, scale, top, gap = 930, 520 / 6.0, 235, 205
    for i, (player, period, minutes, xg, goals) in enumerate(ROWS):
        y = top + i * gap
        T(x0 - 24, y, t[player], 30, s.TXT, "bold", "right")
        T(x0 - 24, y + 44, t[period].format(m=minutes), 18, c["MUT"], ha="right")
        ax.add_patch(Rectangle((x0, y), xg * scale, 40, color=c["BAR"], lw=0))
        T(x0 + xg * scale + 14, y + 6, t["xg"].format(v=xg), 21, c["MUT"])
        ax.add_patch(Rectangle((x0, y + 52), goals * scale, 40, color=c["ACCENT"], lw=0))
        T(x0 + goals * scale + 14, y + 58, t["goal" if goals == 1 else "goals"].format(v=goals), 21, s.TXT, "bold")
    T(1560, 852, s.signature("FotMob", args.lang), 21, c["MUT"], ha="right")

    out = s.out_dir(__file__, args) / f"fenerbahce_strikers_{args.lang}.png"
    fig.savefig(out, facecolor=c["BG"])
    print(out)


if __name__ == "__main__":
    main()
