# Tzolakis at Hull City: busy goalkeeper or elite shot-stopper?

**Question.** Hull City's goalkeeper Tzolakis led the Premier League in saves after 15 matches of 2026-27. Does a high save count mean he is one of the league's best shot-stoppers, or just the busiest?

**Data.**
- FotMob match pages, Premier League 2026-27, matchweeks 1-15 (all 150 matches played before 19 December 2026): each goalkeeper's saves, goals conceded, xGOT faced and goals prevented, match by match.
- `build_snapshot.py` collects and cleans them into two small tables in `snapshot/`: season totals for the 20 goalkeepers who played at least half of the rounds (FotMob's own leaderboard minimum), and Tzolakis's 15 matches. The chart scripts read only these tables.
- Totals are rebuilt from match pages instead of copied from FotMob's season leaderboard. The leaderboard is revised after the fact (on 19 December it already differed by up to 1.0 goals prevented for one keeper), while match-level data can be rebuilt for any cut-off date with `--until`. `--check-leaderboard` prints both side by side.
- The match-by-match chart originally used ESPN; FotMob's match pages give identical saves and goals conceded for all 15 matches, so the whole analysis now comes from one source.
- Raw pages are cached locally and never committed; only the aggregated tables are.

**Method.**
- *Goals prevented* = xGOT faced − goals conceded. xGOT (expected goals on target) rates each shot on target by where it was placed in the goal, so it isolates the goalkeeper's contribution better than save percentage, which ignores shot difficulty.
- Compare the save-count ranking with the goals-prevented ranking, then plot xGOT faced against goals conceded: keepers below the diagonal conceded fewer goals than the shots they faced were worth.

**Findings.**
- Tzolakis faced **82 shots** (58 from inside the box), made **66 saves**, conceded **14** and had an **82.5%** save percentage.
- He is **1st in saves** but **5th in goals prevented (+2.7)**, behind Hornícek (+7.0), Verbruggen (+6.1), Trafford (+5.2) and Kelleher (+4.7).
- Conclusion: a strong season, clearly above average, but much of the save count reflects Hull City's defensive volume. Save totals alone overstate how much he is outperforming peers.

| Match by match | Goals prevented ranking |
|---|---|
| ![Match by match](figures/tzolakis_match_by_match_en.png) | ![Ranking](figures/goals_prevented_ranking_en.png) |

![xGOT faced vs goals conceded](figures/xgot_vs_conceded_en.png)

Turkish versions: `figures/*_tr.png`.

**Reproduce.**
```bash
python analyses/02-tzolakis-goalkeeping/build_snapshot.py --until 2026-12-19   # optional: rebuild snapshot/ from FotMob (~3 min)
python analyses/02-tzolakis-goalkeeping/match_by_match.py --lang en
python analyses/02-tzolakis-goalkeeping/goals_prevented_ranking.py --lang en
python analyses/02-tzolakis-goalkeeping/xgot_vs_conceded.py --lang en
```
