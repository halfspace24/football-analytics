# Half Space · Football Analytics

Data-driven football analysis, mostly on the **Süper Lig** and the **Premier League**: reproducible Python code, the method behind each piece, and the published figures.

Published on X as [@HalfSpace24](https://x.com/HalfSpace24) (in Turkish) and on Substack.

**How this repository is made.** The questions, analysis choices and interpretation are by @HalfSpace24. The code was written with AI assistance (Claude) and every step was run and checked end to end. The [Colab notebook](notebooks/run_xg_model.ipynb) runs the xG model from start to finish without any setup.

## Analyses

| # | Analysis | Question | Data | Techniques |
|---|---|---|---|---|
| 04 | [An xG model from scratch](analyses/04-xg-model/) | How close can a transparent model get to StatsBomb's xG, and what drives chance quality beyond distance and angle? | StatsBomb Open Data (38,309 shots) | logistic regression, splines, freeze-frame features, grouped CV, calibration |
| 03 | [Fenerbahçe's strikers](analyses/03-fenerbahce-strikers/) | Is Fenerbahçe's 0-0 at Kasımpaşa a one-off, or a finishing pattern for Muriqi and Lukaku? | FotMob | non-penalty xG, period splits, shot-level xG/xGOT |
| 02 | [Tzolakis at Hull City](analyses/02-tzolakis-goalkeeping/) | Does leading the league in saves make him an elite shot-stopper? | FotMob | xGOT, goals prevented, ranking vs volume |
| 01 | [Turkey at EURO 2024](analyses/01-turkey-euro-2024/) | Where did Turkey's chances come from, and how did Arda Güler progress the ball? | StatsBomb Open Data | event data, shot map, progressive pass model, mplsoccer |

<p align="center">
  <img src="analyses/02-tzolakis-goalkeeping/figures/xgot_vs_conceded_en.png" width="80%" alt="xGOT faced vs goals conceded, Premier League 2026-27">
</p>

## Approach

- **Question first.** Each piece starts from one question about a team, player or match and answers it with as few charts as possible.
- **Context over raw totals.** Volume stats (saves, goals) are checked against quality-adjusted metrics such as xG, non-penalty xG, xGOT and goals prevented.
- **Verified numbers only.** Every figure comes from a named public source. Numbers are not typed into the chart scripts: each analysis has a collection step that rebuilds them from the source for a fixed cut-off date (see *Data pipeline*).
- **Editorial charts.** One highlight per chart, direct labels instead of legends where possible, and a consistent, colour-blind-checked palette (defined in `halfspace/style.py`).

## Data pipeline

Each analysis separates **collecting** data from **drawing** it:

1. `build_*.py` downloads the source (StatsBomb Open Data from GitHub, or FotMob match pages), caches the raw files in `data/` (git-ignored), cleans them and writes a small tidy table.
2. The chart scripts read only that table.

For FotMob, `halfspace/fotmob.py` reads the JSON that each public page on www.fotmob.com already embeds (`__NEXT_DATA__`), one request per second, with a dated local cache. It does not use private or authenticated endpoints. Data FotMob does not publish this way (for example heatmaps) is not used. Because FotMob's season leaderboards are revised over time, season totals are rebuilt from match pages up to a cut-off date (`--until`), which makes a published figure reproducible later. The resulting aggregated tables are committed in each analysis's `snapshot/` folder, with the source and cut-off date in `snapshot/meta.json`.

## Repository layout

```
analyses/<nn-topic>/   one folder per analysis: build/collection script, chart script(s), README, figures/, snapshot/
halfspace/style.py     shared palette, fonts, logo (icon drawn in code), CLI options
halfspace/fotmob.py    polite reader for FotMob's public match and league pages (cached)
brand/assets/          logo wordmark used on the figures
fonts/                 put DM Sans here (not redistributed, see fonts/README.md)
data/                  local cache for downloaded raw data (git-ignored)
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# optional: add DM Sans to fonts/ (see fonts/README.md)
python analyses/02-tzolakis-goalkeeping/goals_prevented_ranking.py
```

Each script writes to `figures/` next to itself; use `--out <folder>` to write elsewhere.
Environment variables `HALFSPACE_FONT_DIR` and `HALFSPACE_DATA_DIR` override the font and data folders.

## Data and licences

- Code: MIT (see [LICENSE](LICENSE)).
- Raw provider data is never committed. StatsBomb Open Data is downloaded at run time under [its own terms](https://github.com/statsbomb/open-data/blob/master/LICENSE.pdf). FotMob data appears only as small aggregated tables (`snapshot/`), with the source credited on every figure.
- Stack: Python, pandas, scikit-learn, matplotlib, mplsoccer.
