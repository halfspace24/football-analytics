"""Train a simple expected-goals (xG) model on StatsBomb Open Data and compare it with StatsBomb's own xG.

Two logistic regressions on non-penalty shots from the top five leagues, 2015-16:
  * geometry: distance, shot angle, header
  * full:     geometry (with splines) + shot context + freeze-frame features (defenders and goalkeeper position)
Matches are split 75/25 (grouped by match, so no match is in both sets); 5-fold grouped
cross-validation on all shots gives the spread of each metric.

Needs the shot table from build_shots.py. Writes four figures and metrics.json.
Usage: python xg_model.py [--lang en|tr] [--out DIR]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from sklearn.model_selection import GroupKFold, GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, SplineTransformer, StandardScaler

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from halfspace import style as s  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402
from mplsoccer import VerticalPitch  # noqa: E402

SHOTS = s.DATA_DIR / "processed" / "statsbomb_shots.csv"
SEED = 42
GEOMETRY = dict(num=["log_dist", "angle_rad", "header"], cat=[], spline=False)
FULL = dict(num=["log_dist", "angle_rad", "header", "free_kick", "first_time", "one_on_one", "under_pressure",
                 "def_cone", "gk_distance", "gk_in_cone", "gk_missing"],
            cat=["pattern", "tech"], spline=True)

TEXT = {
    "en": dict(
        src="StatsBomb Open Data",
        cal_title="A home-made xG model", cal_sub="Logistic regression · {n:,} shots · top 5 leagues 2015-16",
        cal_chart="Calibration on held-out matches", cal_chart_sub="Shots grouped into 10 bins by predicted xG",
        xpred="Predicted xG", yobs="Actual goal rate", ours="Our model", sb="StatsBomb xG",
        cards=[("{auc:.3f}", "ROC AUC (StatsBomb {sb_auc:.3f})"), ("{ll:.3f}", "Log loss (StatsBomb {sb_ll:.3f})"),
               ("{goals:,} / {xg:,.0f}", "Goals vs our xG, test set")],
        cmp_title="Same shots, two models", cmp_sub="{n:,} held-out shots · each dot is one shot",
        cmp_x="StatsBomb xG", cmp_y="Our xG", corr="Correlation {r:.2f}",
        map_title="Where xG lives",
        map_sub="Right-footed open-play shot · goalkeeper on the line · one defender in the way",
        map_note="Contours: chance of scoring",
        eff_title="Same spot, different shot", eff_sub="Our model's xG for an open-play shot from the penalty spot",
        eff_base="Reference shot", eff=dict(one_on_one="One-on-one", first_time="First time",
                                                    under_pressure="Under pressure", header="Header",
                                                    def2="Two defenders in the way", def0="No defender in the way",
                                                    volley="Volley"),
    ),
    "tr": dict(
        src="StatsBomb Open Data",
        cal_title="Kendi xG modelim", cal_sub="Lojistik regresyon · {n:,} şut · 5 büyük lig 2015-16",
        cal_chart="Test maçlarında kalibrasyon", cal_chart_sub="Şutlar tahmini xG'ye göre 10 gruba ayrıldı",
        xpred="Tahmini xG", yobs="Gerçekleşen gol oranı", ours="Benim modelim", sb="StatsBomb xG",
        cards=[("{auc:.3f}", "ROC AUC (StatsBomb {sb_auc:.3f})"), ("{ll:.3f}", "Log loss (StatsBomb {sb_ll:.3f})"),
               ("{goals:,} / {xg:,.0f}", "Gol ve model xG'si, test seti")],
        cmp_title="Aynı şutlar, iki model", cmp_sub="{n:,} test şutu · her nokta bir şut",
        cmp_x="StatsBomb xG", cmp_y="Benim modelimin xG'si", corr="Korelasyon {r:.2f}",
        map_title="xG sahanın neresinde?", map_sub="Sağ ayak, açık oyun · kaleci çizgide · arada bir savunmacı",
        map_note="Eğriler: gol olma ihtimali",
        eff_title="Aynı nokta, farklı şut", eff_sub="Penaltı noktasından, açık oyunda çekilen bir şutun xG'si",
        eff_base="Referans şut", eff=dict(one_on_one="Kaleciyle karşı karşıya", first_time="Topu durdurmadan",
                                                     under_pressure="Baskı altında", header="Kafa vuruşu",
                                                     def2="Arada iki savunmacı", def0="Arada savunmacı yok",
                                                     volley="Vole"),
    ),
}


# ----------------------------------------------------------------------------- data and model
def prepare(d: pd.DataFrame) -> pd.DataFrame:
    """Non-penalty shots (open play and direct free kicks) and the engineered features."""
    d = d[d.shot_type.isin(["Open Play", "Free Kick"])].copy()
    d["log_dist"] = np.log(d.distance.clip(lower=0.5))
    d["angle_rad"] = np.radians(d.angle)
    d["header"] = (d.body_part == "Head").astype(int)
    d["free_kick"] = (d.shot_type == "Free Kick").astype(int)
    d["pattern"] = d.play_pattern.map({"From Corner": "set_piece", "From Free Kick": "set_piece",
                                       "From Throw In": "throw_in", "From Counter": "counter"}).fillna("regular")
    d["tech"] = d.technique.map({"Volley": "volley", "Half Volley": "volley", "Lob": "lob",
                                 "Overhead Kick": "acrobatic", "Backheel": "acrobatic",
                                 "Diving Header": "acrobatic"}).fillna("normal")
    d["gk_missing"] = d.gk_distance.isna().astype(int)
    d["gk_distance"] = d.gk_distance.fillna(d.gk_distance.median()).clip(upper=20)
    d["gk_in_cone"] = d.gk_in_cone.fillna(1)
    d["def_cone"] = d.defenders_in_cone.clip(upper=4)
    return d


def model(spec: dict):
    parts = [("num", StandardScaler(), spec["num"])]
    if spec["cat"]:
        parts.append(("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), spec["cat"]))
    if spec["spline"]:
        parts.append(("spline", SplineTransformer(n_knots=6, degree=3), ["distance", "angle"]))
    return make_pipeline(ColumnTransformer(parts), LogisticRegression(max_iter=5000))


def scores(y, p) -> dict:
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return dict(log_loss=round(log_loss(y, p), 4), roc_auc=round(roc_auc_score(y, p), 4),
                brier=round(brier_score_loss(y, p), 4))


def cross_validate(d: pd.DataFrame) -> dict:
    res = {k: [] for k in ("geometry", "full", "statsbomb")}
    for tr, te in GroupKFold(n_splits=5).split(d, groups=d.match_id):
        a, b = d.iloc[tr], d.iloc[te]
        for name, spec in (("geometry", GEOMETRY), ("full", FULL)):
            res[name].append(scores(b.goal, model(spec).fit(a, a.goal).predict_proba(b)[:, 1]))
        res["statsbomb"].append(scores(b.goal, b.statsbomb_xg))
    return {k: {m: dict(mean=round(float(np.mean([f[m] for f in v])), 4), sd=round(float(np.std([f[m] for f in v])), 4))
                for m in v[0]} for k, v in res.items()}


def reference_shot(base: pd.DataFrame, **change) -> pd.DataFrame:
    """A synthetic shot from the penalty spot (12 yards, central): right foot, open play,
    goalkeeper on the line, one defender between the ball and the goal."""
    row = dict(distance=12.0, angle=float(np.degrees(2 * np.arctan(4 / 12))), header=0, free_kick=0, first_time=0,
               one_on_one=0, under_pressure=0, def_cone=1, gk_distance=1.0, gk_in_cone=1, gk_missing=0,
               pattern="regular", tech="normal")
    row.update(change)
    r = pd.DataFrame([row])
    r["log_dist"] = np.log(r.distance)
    r["angle_rad"] = np.radians(r.angle)
    return r


# ----------------------------------------------------------------------------- figures
def num(txt: str, lang: str) -> str:
    """Turkish uses a dot as the thousands separator."""
    return txt.replace(",", ".") if lang == "tr" else txt


def canvas():
    fig = plt.figure(figsize=(16, 9), dpi=100, facecolor=s.BG)
    s.add_logo(fig)
    return fig


def header(fig, title, sub, x=0.05):
    fig.add_artist(plt.Line2D([x, x + 0.04], [0.935, 0.935], transform=fig.transFigure, color=s.NEON, lw=4,
                              solid_capstyle="round"))
    fig.text(x, 0.85, title, color=s.TXT, fontsize=40, weight="bold")
    fig.text(x, 0.805, sub, color=s.MUT, fontsize=18)


def style_axes(ax, xlabel, ylabel):
    ax.set_facecolor(s.BG)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.grid(color=s.GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=s.MUT, labelsize=15, length=0)
    ax.set_xlabel(xlabel, color=s.MUT, fontsize=17, labelpad=10)
    ax.set_ylabel(ylabel, color=s.MUT, fontsize=17, labelpad=10)


def fig_calibration(te, p_full, m, t, lang, out):
    fig = canvas()
    fig.patches.append(FancyBboxPatch((0.025, 0.06), 0.33, 0.88, boxstyle="round,pad=0,rounding_size=0.012",
                                      transform=fig.transFigure, fc=s.PANEL, ec="none"))
    fig.add_artist(plt.Line2D([0.05, 0.09], [0.865, 0.865], transform=fig.transFigure, color=s.NEON, lw=4,
                              solid_capstyle="round"))
    fig.text(0.05, 0.79, t["cal_title"], color=s.TXT, fontsize=34, weight="bold")
    fig.text(0.05, 0.75, num(t["cal_sub"].format(n=m["n_shots"]), lang), color=s.MUT, fontsize=13.5)
    vals = dict(auc=m["test"]["full"]["roc_auc"], sb_auc=m["test"]["statsbomb"]["roc_auc"],
                ll=m["test"]["full"]["log_loss"], sb_ll=m["test"]["statsbomb"]["log_loss"],
                goals=int(te.goal.sum()), xg=float(p_full.sum()))
    for i, (big, small) in enumerate(t["cards"]):
        y = 0.60 - i * 0.175
        fig.text(0.05, y, num(big.format(**vals), lang), color=s.NEON if i == 0 else s.TXT, fontsize=50, weight="bold")
        fig.text(0.05, y - 0.045, small.format(**vals), color=s.MUT, fontsize=16)

    ax = fig.add_axes([0.47, 0.17, 0.46, 0.58])
    style_axes(ax, t["xpred"], t["yobs"])
    lim = 0.5
    ax.plot([0, lim], [0, lim], color=s.MUT, lw=1.2, ls=(0, (4, 4)))
    for p, col, lab, z in ((te.statsbomb_xg.values, s.SERIES[1], t["sb"], 2), (p_full, s.NEON, t["ours"], 3)):
        q = pd.qcut(p, 10, labels=False, duplicates="drop")
        g = pd.DataFrame(dict(p=p, y=te.goal.values, q=q)).groupby("q").agg(p=("p", "mean"), y=("y", "mean"))
        ax.plot(g.p, g.y, color=col, lw=2.5, marker="o", ms=10, zorder=z, label=lab)
    ax.set_xlim(0, lim)
    ax.set_ylim(0, lim)
    ax.legend(loc="upper left", frameon=False, labelcolor=s.TXT, fontsize=16)
    fig.text(0.42, 0.85, t["cal_chart"], color=s.TXT, fontsize=24, weight="bold")
    fig.text(0.42, 0.805, t["cal_chart_sub"], color=s.MUT, fontsize=16)
    fig.text(0.955, 0.03, s.signature(t["src"], lang), color=s.MUT, fontsize=15, ha="right")
    fig.savefig(out / f"xg_calibration_{lang}.png", facecolor=s.BG)


def fig_compare(te, p_full, t, lang, out):
    fig = canvas()
    header(fig, t["cmp_title"], num(t["cmp_sub"].format(n=len(te)), lang))
    ax = fig.add_axes([0.30, 0.12, 0.40, 0.62])
    style_axes(ax, t["cmp_x"], t["cmp_y"])
    goal = te.goal.values == 1
    ax.scatter(te.statsbomb_xg[~goal], p_full[~goal], s=9, color=s.NEUTRAL_BAR, alpha=0.5, lw=0)
    ax.scatter(te.statsbomb_xg[goal], p_full[goal], s=12, color=s.NEON, alpha=0.7, lw=0)
    ax.plot([0, 1], [0, 1], color=s.MUT, lw=1.2, ls=(0, (4, 4)))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    r = np.corrcoef(te.statsbomb_xg, p_full)[0, 1]
    fig.text(0.74, 0.62, t["corr"].format(r=r), color=s.TXT, fontsize=24, weight="bold")
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], ls="none", marker="o", ms=12, color=c) for c in (s.NEON, s.NEUTRAL_BAR)]
    fig.legend(handles, ["Goal", "No goal"] if lang == "en" else ["Gol", "Gol değil"], loc="upper left",
               bbox_to_anchor=(0.735, 0.58), frameon=False, labelcolor=s.TXT, fontsize=18, handletextpad=0.4)
    fig.text(0.955, 0.03, s.signature(t["src"], lang), color=s.MUT, fontsize=15, ha="right")
    fig.savefig(out / f"xg_vs_statsbomb_{lang}.png", facecolor=s.BG)
    return round(float(r), 3)


def fig_surface(full_model, train, t, lang, out):
    fig = canvas()
    header(fig, t["map_title"], t["map_sub"])
    ax = fig.add_axes([0.14, 0.05, 0.72, 0.72])
    pitch = VerticalPitch(pitch_type="statsbomb", half=True, pitch_color=s.BG, line_color=s.MUT, linewidth=1.5,
                          line_zorder=3, pad_bottom=-22)
    pitch.draw(ax=ax)
    xs, ys = np.meshgrid(np.linspace(80, 119.5, 120), np.linspace(0.5, 79.5, 160))
    dx, dy = 120 - xs, 40 - ys
    ang = np.degrees(np.abs(np.arctan2(44 - ys, dx) - np.arctan2(36 - ys, dx)))
    grid = reference_shot(train).loc[[0] * xs.size].reset_index(drop=True)
    grid["distance"] = np.hypot(dx, dy).ravel()
    grid["angle"] = ang.ravel()
    grid["log_dist"] = np.log(grid.distance.clip(lower=0.5))
    grid["angle_rad"] = np.radians(grid.angle)
    z = full_model.predict_proba(grid)[:, 1].reshape(xs.shape)
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("hs", ["#4a1a50", "#6a4372", "#3f8f6a", s.SERIES[0], s.NEON])
    ax.contourf(ys, xs, z, levels=[0.01, 0.03, 0.05, 0.1, 0.2, 0.4, 1], cmap=cmap, zorder=1)
    levels = [0.05, 0.1, 0.2, 0.4]
    cs = ax.contour(ys, xs, z, levels=levels, colors=s.TXT, linewidths=1.2, zorder=2)
    centre = z[np.argmin(np.abs(ys[:, 0] - 40))]  # xG along the central line, by distance from goal
    spots = [(40, float(xs[0][np.argmin(np.abs(centre - v))])) for v in levels]
    ax.clabel(cs, fmt=lambda v: f"{v:.0%}" if lang == "en" else f"%{v * 100:.0f}", fontsize=16, colors=s.TXT,
              manual=spots)
    fig.text(0.05, 0.08, t["map_note"], color=s.MUT, fontsize=16)
    fig.text(0.955, 0.03, s.signature(t["src"], lang), color=s.MUT, fontsize=15, ha="right")
    fig.savefig(out / f"xg_surface_{lang}.png", facecolor=s.BG)


def effects(full_model, train) -> dict:
    base = float(full_model.predict_proba(reference_shot(train))[0, 1])
    changes = dict(one_on_one=dict(one_on_one=1), def0=dict(def_cone=0), first_time=dict(first_time=1),
                   under_pressure=dict(under_pressure=1), volley=dict(tech="volley"), def2=dict(def_cone=2),
                   header=dict(header=1))
    return dict(base=round(base, 3), **{k: round(float(full_model.predict_proba(reference_shot(train, **v))[0, 1]), 3)
                                        for k, v in changes.items()})


def fig_effects(eff, t, lang, out):
    fig = canvas()
    header(fig, t["eff_title"], t["eff_sub"])
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1600)
    ax.set_ylim(900, 0)
    ax.axis("off")
    rows = sorted(((k, v) for k, v in eff.items() if k != "base"), key=lambda kv: -kv[1])
    x0, scale, top, step = 560, 820 / 0.3, 255, 74
    base = eff["base"]
    ax.add_patch(Rectangle((x0 + base * scale - 1.5, top - 30), 3, step * len(rows) + 10, color=s.TXT, lw=0,
                           zorder=3))
    ax.text(x0 + base * scale, top - 42, f"{t['eff_base']} · {f"{base:.2f}"}", color=s.MUT, fontsize=16, ha="center")
    for i, (k, v) in enumerate(rows):
        y = top + i * step
        ax.text(x0 - 24, y + 22, t["eff"][k], color=s.TXT, fontsize=20, ha="right", va="center")
        col = s.NEON if v - base > 0.01 else s.NEUTRAL_BAR if base - v > 0.01 else s.MUT
        ax.add_patch(Rectangle((x0, y), v * scale, 44, color=col, lw=0, zorder=2))
        lx = max(x0 + v * scale, x0 + base * scale if abs(v - base) < 0.04 else 0) + 14
        ax.text(lx, y + 22, f"{v:.2f}", color=s.TXT, fontsize=19, weight="bold", va="center")
    fig.text(0.955, 0.03, s.signature(t["src"], lang), color=s.MUT, fontsize=15, ha="right")
    fig.savefig(out / f"xg_context_effects_{lang}.png", facecolor=s.BG)


# ----------------------------------------------------------------------------- main
def main():
    args = s.cli(__doc__.splitlines()[0])
    t = TEXT[args.lang]
    if not SHOTS.exists():
        sys.exit(f"{SHOTS} not found. Run build_shots.py first.")
    s.setup_fonts()
    out = s.out_dir(__file__, args)
    d = prepare(pd.read_csv(SHOTS))
    tr, te = next(GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=SEED).split(d, groups=d.match_id))
    train, test = d.iloc[tr], d.iloc[te]

    geo = model(GEOMETRY).fit(train, train.goal)
    full = model(FULL).fit(train, train.goal)
    p_geo, p_full = geo.predict_proba(test)[:, 1], full.predict_proba(test)[:, 1]
    base = np.full(len(test), train.goal.mean())

    metrics_path = HERE / "metrics.json"
    if metrics_path.exists() and args.lang != "en":
        m = json.loads(metrics_path.read_text())  # CV is language-independent: reuse it
    else:
        m = dict(n_shots=len(d), n_matches=int(d.match_id.nunique()), goal_rate=round(float(d.goal.mean()), 4),
                 n_train=len(train), n_test=len(test),
                 test=dict(baseline=scores(test.goal, base), geometry=scores(test.goal, p_geo),
                           full=scores(test.goal, p_full), statsbomb=scores(test.goal, test.statsbomb_xg)),
                 test_totals=dict(goals=int(test.goal.sum()), xg_full=round(float(p_full.sum()), 1),
                                  xg_statsbomb=round(float(test.statsbomb_xg.sum()), 1)),
                 cv5=cross_validate(d))
    fig_calibration(test, p_full, m, t, args.lang, out)
    m["test_corr_with_statsbomb"] = fig_compare(test, p_full, t, args.lang, out)
    fig_surface(full, train, t, args.lang, out)
    m["context_effects"] = effects(full, train)
    fig_effects(m["context_effects"], t, args.lang, out)
    metrics_path.write_text(json.dumps(m, indent=2) + "\n")
    print(json.dumps(m["test"], indent=1))


if __name__ == "__main__":
    main()
