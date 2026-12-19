"""Premier League goalkeepers ranked by goals prevented (xGOT faced minus goals conceded).

Data: FotMob match pages, Premier League 2026-27, matchweeks 1-15
(snapshot/goalkeepers.csv, built by build_snapshot.py).
Usage: python goals_prevented_ranking.py [--lang en|tr] [--out DIR]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from halfspace import style as s  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from snapshot_data import goalkeepers, ordinal  # noqa: E402

GK = goalkeepers()
TOP10 = [(r.name, round(r.goals_prevented, 1)) for r in GK.head(10).itertuples()]
HIGHLIGHT = "Tzolakis"

TEXT = {
    "en": dict(title="How Tzolakis ranks", sub="Hull City · Premier League 2026-27 · 15 matches",
               cards=[("{rs}", "in saves", s.TXT), ("{rg}", "in goals prevented", s.NEON), ("{gp}", "goals prevented", s.TXT)],
               chart="Goals prevented ranking", chart_sub="Top 10 goalkeepers · xGOT faced minus goals conceded",
               hl_label="Tzolakis (Hull City)"),
    "tr": dict(title="Tzolakis kaçıncı?", sub="Hull City · Premier Lig 2026-27 · 15 maç",
               cards=[("{rs}", "Kurtarış sayısında", s.TXT), ("{rg}", "Engellenen golde", s.NEON), ("{gp}", "Engellenen gol", s.TXT)],
               chart="Engellenen gol sıralaması", chart_sub="İlk 10 kaleci · karşılaşılan xGOT eksi yenilen gol",
               hl_label="Tzolakis (Hull City)"),
}


def main():
    args = s.cli(__doc__.splitlines()[0])
    t = TEXT[args.lang]
    me = GK[GK.name == HIGHLIGHT].iloc[0]
    vals = dict(rs=ordinal(me.rank_saves, args.lang), rg=ordinal(me.rank_goals_prevented, args.lang),
                gp=f"{me.goals_prevented:.1f}")
    t["cards"] = [(v.format(**vals), label, c) for v, label, c in t["cards"]]
    s.setup_fonts()
    fig = plt.figure(figsize=(16, 9), dpi=100, facecolor=s.BG)
    s.add_logo(fig)
    # 1600x900 pixel canvas, y pointing down (mirrors the Canva layout)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1600)
    ax.set_ylim(900, 0)
    ax.axis("off")

    def T(x, y, txt, px, c=s.TXT, w="normal", ha="left"):
        ax.text(x, y, txt, fontsize=px * 0.75, color=c, weight=w, ha=ha, va="top")

    ax.add_patch(Rectangle((40, 54), 528, 792, color=s.PANEL, lw=0))
    T(80, 102, t["title"], 44, w="bold")
    T(80, 177, t["sub"], 20.8, s.MUT)
    for y, (v, label, c) in zip((270, 450, 630), t["cards"]):
        T(80, y, v, 64, c, "bold")
        T(80, y + 84, label, 19.4, s.MUT)

    T(640, 63, t["chart"], 26, w="bold")
    T(640, 104, t["chart_sub"], 17, s.MUT)
    x0, scale, top, row_h = 860, 600 / 7.0, 170, 64
    for i, (name, v) in enumerate(TOP10):
        y = top + i * row_h
        hl = name == HIGHLIGHT
        T(x0 - 20, y + 5, t["hl_label"] if hl else name, 18, s.TXT if hl else s.MUT, "bold" if hl else "normal", "right")
        ax.add_patch(Rectangle((x0, y), v * scale, 30, color=s.NEON if hl else s.NEUTRAL_BAR, lw=0))
        T(x0 + v * scale + 12, y + 5, f"{v:.1f}", 18, s.TXT, "bold")
    T(1560, 862, s.signature("FotMob", args.lang), 15.3, s.MUT, ha="right")

    out = s.out_dir(__file__, args) / f"goals_prevented_ranking_{args.lang}.png"
    fig.savefig(out, facecolor=s.BG)
    print(out)


if __name__ == "__main__":
    main()
