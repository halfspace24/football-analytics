# Half Space · Football Analytics

Data-driven football analysis, mostly on the **Süper Lig** and the **Premier League**: reproducible Python code, the method behind each piece, and the published figures.

Published on X as [@HalfSpace24](https://x.com/HalfSpace24) (Turkish) and on Substack.

## Analyses

| # | Analysis | Question | Data | Techniques |
|---|---|---|---|---|
| 03 | [Fenerbahçe's strikers](analyses/03-fenerbahce-strikers/) | Is Fenerbahçe's 0-0 at Kasımpaşa a one-off, or a finishing pattern for Muriqi and Lukaku? | FotMob | non-penalty xG, period splits, shot-level xG/xGOT |
| 02 | [Tzolakis at Hull City](analyses/02-tzolakis-goalkeeping/) | Does leading the league in saves make him an elite shot-stopper? | FotMob, ESPN | xGOT, goals prevented, ranking vs volume |
| 01 | [Turkey at EURO 2024](analyses/01-turkey-euro-2024/) | Where did Turkey's chances come from, and how did Arda Güler progress the ball? | StatsBomb Open Data | event data, shot map, progressive pass model, mplsoccer |

<p align="center">
  <img src="analyses/02-tzolakis-goalkeeping/figures/xgot_vs_conceded_en.png" width="80%" alt="xGOT faced vs goals conceded, Premier League 2026-27">
</p>

## Approach

- **Question first.** Each piece starts from one question about a team, player or match and answers it with as few charts as possible.
- **Context over raw totals.** Volume stats (saves, goals) are checked against quality-adjusted metrics such as xG, non-penalty xG, xGOT and goals prevented.
- **Verified numbers only.** Every figure comes from a named public source, and the collection date is recorded in each script.
- **Editorial charts.** One highlight per chart, direct labels instead of legends where possible, and a consistent, colour-blind-checked palette (defined in `halfspace/style.py`).
- **Bilingual output.** Every figure can be rendered in English or Turkish with `--lang`.

## Repository layout

```
analyses/<nn-topic>/   one folder per analysis: script(s), README (question, data, method, findings), figures/
halfspace/style.py     shared palette, fonts, logo (icon drawn in code), CLI options
brand/assets/          logo wordmark used on the figures
fonts/                 put DM Sans here (not redistributed, see fonts/README.md)
data/                  local cache for downloaded raw data (git-ignored)
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# optional: add DM Sans to fonts/ (see fonts/README.md)
python analyses/02-tzolakis-goalkeeping/goals_prevented_ranking.py --lang en
```

Each script writes to `figures/` next to itself; use `--out <folder>` to write elsewhere.
Environment variables `HALFSPACE_FONT_DIR` and `HALFSPACE_DATA_DIR` override the font and data folders.

## Data and licences

- Code: MIT (see [LICENSE](LICENSE)).
- Raw provider data is never committed. StatsBomb Open Data is downloaded at run time under [its own terms](https://github.com/statsbomb/open-data/blob/master/LICENSE.pdf). FotMob and ESPN figures appear only as the small set of aggregated numbers needed for each chart, with the source credited on every figure.
- Stack: Python, matplotlib, mplsoccer.
