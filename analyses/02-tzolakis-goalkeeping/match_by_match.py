"""Tzolakis (Hull City): opponent shots on target per match, split into saves and goals.

Data: FotMob match pages, Premier League 2026-27, first 15 matches
(snapshot/tzolakis_matches.csv, built by build_snapshot.py).
Usage: python match_by_match.py [--lang en|tr] [--out DIR]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from halfspace import style as s  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from snapshot_data import hull_matches  # noqa: E402

HM = hull_matches()
# (opponent, Hull City score first, saves, goals conceded)
MATCHES = [(r.opponent, f"{r.goals_for}-{r.goals_against}", int(r.saves), int(r.goals_conceded))
           for r in HM.itertuples()]
SAVES, CONCEDED = int(HM.saves.sum()), int(HM.goals_conceded.sum())
SAVE_PCT = 100 * SAVES / (SAVES + CONCEDED)

TEXT = {
    "en": dict(title="The Tzolakis wall", sub="Hull City · Premier League 2026-27 · 15 matches",
               stats=[(f"{SAVES}", "Saves"), (f"{SAVE_PCT:.1f}%", "Save percentage"), (f"{CONCEDED}", "Goals conceded")],
               chart="Match by match: opponent shots on target", saved="Saved by Tzolakis", goal="Goal",
               note="Number next to bar: saves", xlabel="Opponent shots on target"),
    "tr": dict(title="Tzolakis duvarı", sub="Hull City · Premier Lig 2026-27 · 15 maç",
               stats=[(f"{SAVES}", "Kurtarış"), (f"%{SAVE_PCT:.1f}", "Kurtarma yüzdesi"), (f"{CONCEDED}", "Yenilen gol")],
               chart="Maç maç: kaleye gelen rakip şutları", saved="Tzolakis kurtardı", goal="Gol oldu",
               note="Çubuğun yanındaki sayı: kurtarış", xlabel="Rakibin isabetli şutları"),
}


def main():
    args = s.cli(__doc__.splitlines()[0])
    t = TEXT[args.lang]
    s.setup_fonts()
    saved_c, goal_c = s.SERIES[0], s.SERIES[1]
    fig = plt.figure(figsize=(16, 9), dpi=100, facecolor=s.BG)
    s.add_logo(fig)

    # left panel with headline numbers
    fig.patches.append(FancyBboxPatch((0.025, 0.06), 0.33, 0.88, boxstyle="round,pad=0,rounding_size=0.012",
                                      transform=fig.transFigure, fc=s.PANEL, ec="none"))
    fig.add_artist(plt.Line2D([0.05, 0.11], [0.865, 0.865], transform=fig.transFigure, color=s.NEON, lw=4,
                              solid_capstyle="round"))
    fig.text(0.05, 0.80, t["title"], color=s.TXT, fontsize=40, weight="bold")
    fig.text(0.05, 0.755, t["sub"], color=s.MUT, fontsize=15)
    y = 0.63
    for big, small in t["stats"]:
        fig.text(0.05, y, big, color=s.TXT, fontsize=46, weight="bold")
        fig.text(0.05, y - 0.045, small, color=s.MUT, fontsize=14)
        y -= 0.155

    # stacked bars: saves + goals = opponent shots on target
    ax = fig.add_axes([0.55, 0.11, 0.41, 0.69])
    ax.set_facecolor(s.BG)
    n = len(MATCHES)
    for yy, (opp, score, sv, gl) in zip(range(n - 1, -1, -1), MATCHES):
        ax.barh(yy, sv, height=0.62, color=saved_c, edgecolor=s.BG, linewidth=2)
        if gl:
            ax.barh(yy, gl, left=sv, height=0.62, color=goal_c, edgecolor=s.BG, linewidth=2)
        hull, other = (int(x) for x in score.split("-"))
        col = s.WIN if hull > other else s.LOSS if hull < other else s.DRAW
        ax.text(-1.25, yy, opp, ha="right", va="center", color=s.TXT, fontsize=12.5)
        ax.text(-0.25, yy, score, ha="right", va="center", color=col, fontsize=12.5, weight="bold")
        ax.text(sv + gl + 0.2, yy, str(sv), ha="left", va="center", color=s.TXT, fontsize=11.5, weight="bold")
    ax.set_xlim(0, 11)
    ax.set_ylim(-0.7, n - 0.3)
    ax.set_yticks([])
    ax.set_xticks(range(0, 11, 2))
    ax.tick_params(colors=s.MUT, labelsize=11, length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.grid(axis="x", color=s.GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel(t["xlabel"], color=s.MUT, fontsize=12, labelpad=8)

    fig.text(0.42, 0.905, t["chart"], color=s.TXT, fontsize=16, weight="bold")
    lx = 0.42
    for col, lab in ((saved_c, t["saved"]), (goal_c, t["goal"])):
        fig.patches.append(FancyBboxPatch((lx, 0.862), 0.012, 0.018, boxstyle="round,pad=0,rounding_size=0.003",
                                          transform=fig.transFigure, fc=col, ec="none"))
        fig.text(lx + 0.017, 0.864, lab, color=s.TXT, fontsize=12)
        lx += 0.13
    fig.text(0.42, 0.83, t["note"], color=s.MUT, fontsize=11)
    fig.text(0.975, 0.025, s.signature("FotMob", args.lang), color=s.MUT, fontsize=11, ha="right")

    out = s.out_dir(__file__, args) / f"tzolakis_match_by_match_{args.lang}.png"
    fig.savefig(out, facecolor=s.BG)
    print(out)


if __name__ == "__main__":
    main()
