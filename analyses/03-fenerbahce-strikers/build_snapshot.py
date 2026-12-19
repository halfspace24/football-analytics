"""Collect and clean the Fenerbahçe striker data behind this analysis from FotMob match pages.

For every Fenerbahçe Süper Lig match kicked off before --until, writes two tidy tables to ./snapshot/:

  strikers_matches.csv  one row per appearance of each striker: minutes, shots, non-penalty xG and goals
                        (summed from the shot map), penalties taken and scored
  team_matches.csv      Fenerbahçe's team totals per match from the match stats panel: shots, xG,
                        shots on target, xGOT

Non-penalty xG is summed shot by shot (situation != "Penalty", own goals excluded) instead of reading
the rounded per-match "xG Non-penalty" stat, so totals do not pick up rounding error.
Raw pages are cached under $HALFSPACE_DATA_DIR/fotmob/ (git-ignored). The published figures use
--until 2026-12-19 (Süper Lig matchweeks 1-16).

Usage: python build_snapshot.py [--until YYYY-MM-DD]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from halfspace import fotmob  # noqa: E402

LEAGUE, TEAM = 71, 8695  # Süper Lig, Fenerbahçe
PLAYERS = {"Vedat Muriqi": "muriqi", "Romelu Lukaku": "lukaku"}


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--until", default=dt.date.today().isoformat(), help="only matches before this date (YYYY-MM-DD)")
    args = p.parse_args()

    players, team = [], []
    fixtures = [fx for fx in fotmob.league_matches(LEAGUE, until=args.until)
                if TEAM in (int(fx["home"]["id"]), int(fx["away"]["id"]))]
    for rnd, fx in enumerate(sorted(fixtures, key=lambda f: f["status"]["utcTime"]), 1):
        m = fotmob.match(fx["id"])
        home, away = fotmob.teams(m)
        us, them = (home, away) if home["id"] == TEAM else (away, home)
        base = dict(match_id=int(fx["id"]), date=fx["status"]["utcTime"][:10], round=rnd, opponent=them["name"],
                    venue="H" if us is home else "A", goals_for=us["score"], goals_against=them["score"])
        shots = [x for x in fotmob.shots(m) if not x.get("isOwnGoal")]
        ts, side = fotmob.team_stats(m), 0 if us is home else 1
        team.append(dict(base, shots=int(ts["total_shots"][side]), xg=float(ts["expected_goals"][side]),
                         shots_on_target=int(ts["ShotsOnTarget"][side]),
                         xgot=float(ts["expected_goals_on_target"][side])))
        for ps in fotmob.player_stats(m):
            if ps["player"] not in PLAYERS or not ps.get("Minutes played"):
                continue
            mine = [x for x in shots if x["playerId"] == ps["player_id"]]
            pens = [x for x in mine if x["situation"] == "Penalty"]
            np_ = [x for x in mine if x["situation"] != "Penalty"]
            players.append(dict(base, player=PLAYERS[ps["player"]], minutes=ps["Minutes played"], shots=len(mine),
                                np_xg=round(sum(x["expectedGoals"] for x in np_), 3),
                                np_goals=sum(x["eventType"] == "Goal" for x in np_),
                                penalties=len(pens), penalty_goals=sum(x["eventType"] == "Goal" for x in pens)))

    out = HERE / "snapshot"
    out.mkdir(exist_ok=True)
    pd.DataFrame(players).to_csv(out / "strikers_matches.csv", index=False)
    pd.DataFrame(team).to_csv(out / "team_matches.csv", index=False)
    meta = dict(source="FotMob match pages (www.fotmob.com/match/<id>)", league="Süper Lig 2026-27",
                matches_before=args.until, matches=len(team), collected=dt.date.today().isoformat())
    (out / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    d = pd.DataFrame(players)
    print(d.groupby("player")[["minutes", "np_xg", "np_goals", "penalties", "penalty_goals"]].sum().round(2))
    print(f"{len(team)} matches -> {out}")


if __name__ == "__main__":
    main()
