# Fenerbahçe's strikers: creating chances, missing goals

**Question.** Fenerbahçe drew 0-0 at Kasımpaşa (Süper Lig, matchweek 16) despite 21 shots and 2.05 xG. Is this a one-off, or a pattern in how Vedat Muriqi and Romelu Lukaku convert chances?

**Data.** FotMob match pages, Süper Lig 2026-27, matchweeks 1-16 (Fenerbahçe's 16 matches before 19 December 2026). `build_snapshot.py` collects and cleans them into `snapshot/strikers_matches.csv` (one row per Muriqi or Lukaku appearance: minutes, shots, non-penalty xG and goals, penalties) and `snapshot/team_matches.csv` (Fenerbahçe's shots, xG, shots on target and xGOT per match). Non-penalty xG is summed shot by shot from the shot map, so the totals carry no per-match rounding. The chart script reads only these tables. Transfer fees and wages come from press reports (not officially confirmed) and are used only in the written piece, not in the chart.

**Method.**
- Non-penalty xG and goals per player, so that penalties do not mask open-play finishing. Muriqi did not score either of his two league penalties.
- Split Muriqi's season into his first 6 and last 10 league matches to separate a hot start from the current run.
- Match context from FotMob shot maps (xG and xGOT per shot) for the Kasımpaşa match and two European games.

**Findings.**
- **Kasımpaşa 0-0 Fenerbahçe:** 21 shots and 2.05 xG for Fenerbahçe, but only 3 shots on target worth 0.69 xGOT. Chance creation was not the issue: Mason Greenwood created 8 chances.
- **Muriqi:** 8 league goals from 8.09 non-penalty xG overall, but split very unevenly. First 6 matches: 6 goals from 3.92 xG (4 of them in an 8-0 win over Eyüpspor). Last 10 matches: **2 goals from 4.17 xG**, plus two missed penalties.
- **Lukaku:** **1 goal from 2.58 xG** in 14 league matches (568 minutes). Low xG for a starting striker suggests the problem is getting into scoring positions, not only finishing.
- In Europe, Muriqi missed a 0.48 xG chance at 1-1 against Roma and a 0.70 xG chance at 0-1 away to Aston Villa, both in matches that were still open.

![Goals vs non-penalty xG](figures/fenerbahce_strikers_en.png)

This piece uses Fenerbahçe's navy and yellow instead of the default purple palette.

Turkish version: `figures/fenerbahce_strikers_tr.png`.

**Reproduce.**
```bash
python analyses/03-fenerbahce-strikers/build_snapshot.py --until 2026-12-19   # optional: rebuild snapshot/ from FotMob
python analyses/03-fenerbahce-strikers/strikers.py --lang en
```
