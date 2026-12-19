"""Collect and clean the goalkeeper data behind this analysis from FotMob match pages.

For every finished Premier League match kicked off before --until, reads each goalkeeper's match stats
(saves, goals conceded, xGOT faced, goals prevented) and writes two tidy tables to ./snapshot/:

  goalkeepers.csv      season totals per goalkeeper (only keepers with at least half of the rounds played,
                       the same minimum FotMob uses on its leaderboards)
  tzolakis_matches.csv Hull City's matches, one row each, with Tzolakis's numbers

Totals are summed from match pages rather than read from FotMob's season leaderboard, because the
leaderboard is revised over time; the match-level route can be rebuilt for any cut-off date.
Raw pages are cached under $HALFSPACE_DATA_DIR/fotmob/ (git-ignored). The published figures use
--until 2026-12-19 (Premier League matchweeks 1-15).

Usage: python build_snapshot.py [--until YYYY-MM-DD] [--check-leaderboard]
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

LEAGUE, SEASON = 47, 36781  # Premier League 2026-27
TEAM, KEEPER = 8667, "Konstantinos Tzolakis"  # Hull City


def collect(until: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows, hull = [], []
    matches = fotmob.league_matches(LEAGUE, until=until)
    for i, fx in enumerate(matches, 1):
        m = fotmob.match(fx["id"])
        home, away = fotmob.teams(m)
        for p in fotmob.player_stats(m):
            if not p["goalkeeper"] or not p.get("Minutes played"):
                continue  # unused substitutes have an empty stats list
            row = dict(match_id=int(fx["id"]), date=fx["status"]["utcTime"][:10], player_id=p["player_id"],
                       player=p["player"], team_id=p["team_id"], team=p["team"], minutes=p["Minutes played"],
                       saves=p.get("Saves") or 0, goals_conceded=p.get("Goals conceded") or 0,
                       xgot_faced=p.get("xGOT faced") or 0.0, goals_prevented=p.get("Goals prevented") or 0.0)
            rows.append(row)
            if p["player"] == KEEPER:
                us, them = (home, away) if home["id"] == TEAM else (away, home)
                hull.append(dict(date=row["date"], opponent=them["name"], venue="H" if us is home else "A",
                                 goals_for=us["score"], goals_against=them["score"], saves=row["saves"],
                                 goals_conceded=row["goals_conceded"], xgot_faced=row["xgot_faced"],
                                 goals_prevented=row["goals_prevented"]))
        if i % 25 == 0:
            print(f"  {i}/{len(matches)} matches")
    return pd.DataFrame(rows), pd.DataFrame(hull)


def season_table(gk: pd.DataFrame, rounds: int) -> pd.DataFrame:
    t = (gk.sort_values("date").groupby("player_id")
         .agg(player=("player", "last"), team=("team", "last"), matches=("match_id", "nunique"),
              minutes=("minutes", "sum"), saves=("saves", "sum"), goals_conceded=("goals_conceded", "sum"),
              xgot_faced=("xgot_faced", "sum"), goals_prevented=("goals_prevented", "sum"))
         .reset_index())
    t = t[t.matches >= rounds / 2].copy()
    # FotMob's save percentage: saves / shots on target faced (saves + goals conceded)
    t["save_pct"] = (100 * t.saves / (t.saves + t.goals_conceded)).round(1)
    t["xgot_faced"] = t.xgot_faced.round(2)
    t["goals_prevented"] = t.goals_prevented.round(2)
    t["rank_saves"] = t.saves.rank(ascending=False, method="min").astype(int)
    t["rank_goals_prevented"] = t.goals_prevented.rank(ascending=False, method="min").astype(int)
    return t.sort_values("goals_prevented", ascending=False)


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--until", default=dt.date.today().isoformat(), help="only matches before this date (YYYY-MM-DD)")
    p.add_argument("--check-leaderboard", action="store_true",
                   help="also print FotMob's live goals-prevented leaderboard next to the rebuilt totals")
    args = p.parse_args()

    gk, hull = collect(args.until)
    rounds = int(hull.shape[0]) or int(gk.groupby("team_id").match_id.nunique().max())
    table = season_table(gk, rounds)
    out = HERE / "snapshot"
    out.mkdir(exist_ok=True)
    table.to_csv(out / "goalkeepers.csv", index=False)
    hull.to_csv(out / "tzolakis_matches.csv", index=False)
    meta = dict(source="FotMob match pages (www.fotmob.com/match/<id>)", league="Premier League 2026-27",
                matches_before=args.until, matches=int(gk.match_id.nunique()), collected=dt.date.today().isoformat())
    (out / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(table.head(10).to_string(index=False))
    print(f"\n{len(table)} goalkeepers, {len(hull)} Hull City matches -> {out}")

    if args.check_leaderboard:
        live = pd.DataFrame(fotmob.league_stat(LEAGUE, SEASON, "_goals_prevented"))
        cmp = table.merge(live[["player_id", "value"]], on="player_id", how="left")
        cmp["diff"] = (cmp.goals_prevented - cmp.value).round(2)
        print("\nRebuilt vs FotMob leaderboard today (differences = later revisions on FotMob's side):")
        print(cmp[["player", "goals_prevented", "value", "diff"]].to_string(index=False))


if __name__ == "__main__":
    main()
