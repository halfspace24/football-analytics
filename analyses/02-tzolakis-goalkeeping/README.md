# Tzolakis at Hull City: busy goalkeeper or elite shot-stopper?

**Question.** Hull City's goalkeeper Tzolakis led the Premier League in saves after 15 matches of 2026-27. Does a high save count mean he is one of the league's best shot-stoppers, or just the busiest?

**Data.**
- FotMob season statistics, Premier League 2026-27, collected on 19 December 2026: saves, save percentage, goals conceded, xGOT faced, goals prevented for 20 goalkeepers.
- ESPN match pages for the match-by-match split of opponent shots on target.
- Only the derived numbers needed for the charts are stored in the scripts; no raw provider data is committed.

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
python analyses/02-tzolakis-goalkeeping/match_by_match.py --lang en
python analyses/02-tzolakis-goalkeeping/goals_prevented_ranking.py --lang en
python analyses/02-tzolakis-goalkeeping/xgot_vs_conceded.py --lang en
```
