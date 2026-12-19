"""Build a tidy shot table from StatsBomb Open Data (top five leagues, 2015-16).

Downloads every match file for the chosen competitions, keeps only Shot events, derives the
model features (geometry, context, freeze-frame counts) and writes one row per shot to
$HALFSPACE_DATA_DIR/processed/statsbomb_shots.csv. Raw event files are cached in
$HALFSPACE_DATA_DIR/statsbomb (git-ignored); pass --no-cache to delete each one after parsing.

Usage: python build_shots.py [--workers 16] [--no-cache]
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from halfspace import style as s  # noqa: E402

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data"
# (competition_id, season_id): Premier League, La Liga, Bundesliga, Serie A, Ligue 1 — all 2015-16
COMPETITIONS = [(2, 27), (11, 27), (9, 27), (12, 27), (7, 27)]
GOAL_X, POST_L, POST_R = 120.0, 36.0, 44.0  # StatsBomb pitch is 120 x 80 yards

FIELDS = ["match_id", "competition_id", "team", "player", "minute", "period", "x", "y", "distance", "angle",
          "body_part", "shot_type", "play_pattern", "technique", "first_time", "one_on_one", "under_pressure",
          "defenders_in_cone", "players_in_cone", "gk_distance", "gk_in_cone", "statsbomb_xg", "goal"]


def fetch(rel: str, cache: bool) -> list | dict:
    path = s.DATA_DIR / "statsbomb" / rel
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
    else:
        for attempt in range(5):  # GitHub occasionally drops a connection under parallel downloads
            try:
                with urllib.request.urlopen(f"{BASE}/{rel}", timeout=60) as r:
                    raw = r.read()
                break
            except OSError:
                if attempt == 4:
                    raise
                time.sleep(2 ** attempt)
        data = json.loads(raw)
        if cache:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
    return data


def in_cone(px: float, py: float, sx: float, sy: float) -> bool:
    """Is point (px, py) inside the triangle formed by the shot location and the two posts?"""
    def side(ax, ay, bx, by):
        return (bx - ax) * (py - ay) - (by - ay) * (px - ax)
    d1 = side(sx, sy, GOAL_X, POST_L)
    d2 = side(GOAL_X, POST_L, GOAL_X, POST_R)
    d3 = side(GOAL_X, POST_R, sx, sy)
    neg, pos = (d1 < 0) or (d2 < 0) or (d3 < 0), (d1 > 0) or (d2 > 0) or (d3 > 0)
    return not (neg and pos)


def shot_row(e: dict, match_id: int, comp: int) -> dict:
    sh = e["shot"]
    x, y = e["location"][:2]
    dx, dy = GOAL_X - x, 40.0 - y
    # visible goal mouth angle, in degrees (0 on the goal line outside the posts, 180 on the line between them)
    a = math.atan2(POST_R - y, dx) - math.atan2(POST_L - y, dx)
    ff = sh.get("freeze_frame", [])
    opp = [p for p in ff if not p["teammate"]]
    gk = [p for p in opp if p["position"]["name"] == "Goalkeeper"]
    gk_loc = gk[0]["location"] if gk else None
    return dict(
        match_id=match_id, competition_id=comp, team=e["team"]["name"], player=e["player"]["name"],
        minute=e["minute"], period=e["period"], x=x, y=y,
        distance=round(math.hypot(dx, dy), 3), angle=round(math.degrees(abs(a)), 3),
        body_part=sh["body_part"]["name"], shot_type=sh["type"]["name"], play_pattern=e["play_pattern"]["name"],
        technique=sh["technique"]["name"], first_time=int(sh.get("first_time", False)),
        one_on_one=int(sh.get("one_on_one", False)), under_pressure=int(e.get("under_pressure", False)),
        defenders_in_cone=sum(in_cone(*p["location"][:2], x, y) for p in opp if p not in gk),
        players_in_cone=sum(in_cone(*p["location"][:2], x, y) for p in ff if p not in gk),
        gk_distance=round(math.hypot(GOAL_X - gk_loc[0], 40 - gk_loc[1]), 3) if gk_loc else "",
        gk_in_cone=int(in_cone(*gk_loc[:2], x, y)) if gk_loc else "",
        statsbomb_xg=sh["statsbomb_xg"], goal=int(sh["outcome"]["name"] == "Goal"),
    )


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--workers", type=int, default=16)
    p.add_argument("--no-cache", action="store_true", help="do not keep raw event files on disk")
    args = p.parse_args()
    cache = not args.no_cache

    jobs = []
    for comp, season in COMPETITIONS:
        for m in fetch(f"matches/{comp}/{season}.json", cache=True):
            jobs.append((m["match_id"], comp))
    print(f"{len(jobs)} matches")

    def work(job):
        mid, comp = job
        ev = fetch(f"events/{mid}.json", cache)
        return [shot_row(e, mid, comp) for e in ev if e["type"]["name"] == "Shot"]

    out = s.DATA_DIR / "processed" / "statsbomb_shots.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".partial")  # only replaces the final file once every match has been read
    n = 0
    with tmp.open("w", newline="", encoding="utf-8") as f, ThreadPoolExecutor(args.workers) as pool:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for i, rows in enumerate(pool.map(work, jobs), 1):
            w.writerows(rows)
            n += len(rows)
            if i % 200 == 0:
                print(f"  {i}/{len(jobs)} matches, {n} shots")
    tmp.replace(out)
    print(f"{n} shots -> {out}")


if __name__ == "__main__":
    main()
