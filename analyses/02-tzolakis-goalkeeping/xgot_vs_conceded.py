"""Premier League goalkeepers: xGOT faced vs goals conceded (distance from the diagonal = goals prevented).

Data: FotMob, Premier League 2026-27 season stats (collected 19 Dec 2026).
Usage: python xgot_vs_conceded.py [--lang en|tr] [--out DIR]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from halfspace import style as s  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

# (goalkeeper, club, goals conceded, goals prevented). xGOT faced = conceded + prevented.
KEEPERS = [
    ("Hornícek", "Newcastle United", 20, 7.0), ("Verbruggen", "Brighton", 11, 6.1), ("Trafford", "Leeds United", 12, 5.2),
    ("Kelleher", "Brentford", 13, 4.7), ("Tzolakis", "Hull City", 14, 2.7), ("Alisson", "Liverpool", 15, 1.7),
    ("Suzuki", "Aston Villa", 19, 1.6), ("E. Martínez", "Chelsea", 22, 0.8), ("Walton", "Ipswich Town", 21, 0.8),
    ("Raya", "Arsenal", 12, 0.8), ("Donnarumma", "Manchester City", 20, 0.6), ("Kinský", "Tottenham Hotspur", 15, 0.0),
    ("Lammens", "Manchester United", 32, -0.7), ("Henderson", "Crystal Palace", 25, -0.8),
    ("Petrović", "Bournemouth", 21, -0.9), ("Sels", "Nottingham Forest", 20, -0.9), ("Leno", "Fulham", 20, -1.0),
    ("Roefs", "Sunderland", 23, -2.0), ("Pickford", "Everton", 21, -2.2), ("Rushworth", "Coventry City", 33, -8.8),
]
HIGHLIGHT = "Tzolakis"
LABELLED = {"Hornícek": (8, -22), "Verbruggen": (10, -6), "Rushworth": (-12, 10), "Lammens": (10, -16)}

TEXT = {
    "en": dict(title="Most saves doesn't mean best goalkeeper", sub="Premier League 2026-27 · each dot is a goalkeeper",
               below="Conceded FEWER than xGOT", above="Conceded MORE than xGOT", diag="goals conceded = xGOT",
               x="xGOT faced", y="Goals conceded", hl="Tzolakis (Hull City)\n+2.7 goals prevented",
               r1="Rank in saves", r2="Rank in goals prevented", v1="1st", v2="5th"),
    "tr": dict(title="En çok kurtarış yapan, en iyi kaleci değil", sub="Premier Lig 2026-27 · her nokta bir kaleci",
               below="xGOT'tan AZ gol yiyenler", above="xGOT'tan FAZLA gol yiyenler", diag="yenilen gol = xGOT",
               x="Karşılaşılan xGOT", y="Yenilen gol", hl="Tzolakis (Hull City)\n+2.7 engellenen gol",
               r1="Kurtarış sayısında", r2="Engellenen golde", v1="1.", v2="5."),
}


def main():
    args = s.cli(__doc__.splitlines()[0])
    t = TEXT[args.lang]
    s.setup_fonts()
    fig = plt.figure(figsize=(16, 9), dpi=100, facecolor=s.BG)
    s.add_logo(fig)
    ax = fig.add_axes([0.08, 0.12, 0.6, 0.66])
    ax.set_facecolor(s.BG)
    lo, hi = 8, 36
    ax.plot([lo, hi], [lo, hi], color=s.MUT, lw=1.5, ls=(0, (5, 4)), zorder=1)
    ax.fill_between([lo, hi], [lo, hi], lo, color=s.PANEL, zorder=0)
    ax.text(34.5, 9.2, t["below"], color=s.MUT, fontsize=13, ha="right")
    ax.text(13.2, 30.5, t["above"], color=s.MUT, fontsize=13, ha="left")
    ax.text(33.0, 33.9, t["diag"], color=s.MUT, fontsize=11.5, rotation=36, ha="center", va="bottom")

    for name, _club, conceded, prevented in KEEPERS:
        xgot = conceded + prevented
        if name == HIGHLIGHT:
            ax.scatter(xgot, conceded, s=320, color=s.NEON, edgecolor=s.BG, linewidth=2.5, zorder=4)
            ax.annotate(t["hl"], (xgot, conceded), xytext=(20.2, 15.6), textcoords="data", color=s.TXT, fontsize=14,
                        weight="bold", ha="left", va="center",
                        arrowprops=dict(arrowstyle="-", color=s.NEON, lw=1.5, shrinkA=4, shrinkB=9))
            continue
        ax.scatter(xgot, conceded, s=110, color=s.MUT, edgecolor=s.BG, linewidth=2, zorder=3)
        if name in LABELLED:
            dx, dy = LABELLED[name]
            ax.annotate(f"{name}: {prevented:+.1f}".replace("-", "−"), (xgot, conceded), xytext=(dx, dy),
                        textcoords="offset points", color=s.MUT, fontsize=12, ha="left" if dx > 0 else "right",
                        va="center")

    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xticks(range(10, 36, 5))
    ax.set_yticks(range(10, 36, 5))
    ax.tick_params(colors=s.MUT, labelsize=12, length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.grid(color=s.GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel(t["x"], color=s.MUT, fontsize=13, labelpad=10)
    ax.set_ylabel(t["y"], color=s.MUT, fontsize=13, labelpad=10)

    fig.add_artist(plt.Line2D([0.08, 0.12], [0.935, 0.935], transform=fig.transFigure, color=s.NEON, lw=4,
                              solid_capstyle="round"))
    fig.text(0.08, 0.865, t["title"], color=s.TXT, fontsize=32, weight="bold")
    fig.text(0.08, 0.825, t["sub"], color=s.MUT, fontsize=14.5)
    px = 0.66
    fig.text(px, 0.56, t["r1"], color=s.MUT, fontsize=15)
    fig.text(px, 0.485, t["v1"], color=s.TXT, fontsize=52, weight="bold")
    fig.text(px, 0.39, t["r2"], color=s.MUT, fontsize=15)
    fig.text(px, 0.315, t["v2"], color=s.NEON, fontsize=52, weight="bold")
    fig.text(0.955, 0.04, s.signature("FotMob", args.lang), color=s.MUT, fontsize=12.5, ha="right")

    out = s.out_dir(__file__, args) / f"xgot_vs_conceded_{args.lang}.png"
    fig.savefig(out, facecolor=s.BG)
    print(out)


if __name__ == "__main__":
    main()
