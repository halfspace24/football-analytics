"""Small, polite client for FotMob's public web pages.

FotMob has no public API. Every page on www.fotmob.com embeds the data it renders as JSON in a
`__NEXT_DATA__` script tag; this module reads that JSON and nothing else. It does not call
authenticated or undocumented endpoints, does not rotate user agents or proxies, and waits between
requests. Pages that FotMob does not serve this way (for example heatmaps) are out of scope.

Every page is cached under $HALFSPACE_DATA_DIR/fotmob/<YYYY-MM-DD>/ (git-ignored), so a rerun on the
same day reads from disk, and a dated cache can be kept to reproduce a published snapshot.
FotMob's terms apply to the data: keep it local and publish only aggregated numbers with credit.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import time
import urllib.request
from pathlib import Path

from . import style as s

BASE = "https://www.fotmob.com"
USER_AGENT = "Mozilla/5.0 (compatible; halfspace-football-analytics)"
DELAY = 1.0  # seconds between network requests
_NEXT = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)
_last = 0.0


def cache_dir(day: str | None = None) -> Path:
    return s.DATA_DIR / "fotmob" / (day or dt.date.today().isoformat())


def page(path: str, day: str | None = None) -> dict:
    """pageProps of a www.fotmob.com page, e.g. page('/match/5795560')."""
    global _last
    f = cache_dir(day) / (re.sub(r"[^A-Za-z0-9_-]+", "_", path.strip("/")) + ".json")
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    wait = DELAY - (time.time() - _last)
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(BASE + path, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        html = r.read().decode("utf-8")
    _last = time.time()
    m = _NEXT.search(html)
    if not m:
        raise RuntimeError(f"No __NEXT_DATA__ on {path}; the page layout may have changed.")
    props = json.loads(m.group(1))["props"]["pageProps"]
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")
    return props


# ----------------------------------------------------------------------------- leagues and matches
def league_matches(league_id: int, until: str | None = None, day: str | None = None) -> list[dict]:
    """Finished league matches of the current season, kicked off before `until` (YYYY-MM-DD, exclusive)."""
    fx = page(f"/leagues/{league_id}/overview/x", day)["fixtures"]["allMatches"]
    out = [m for m in fx if m["status"].get("finished") and not m["status"].get("cancelled")]
    if until:
        out = [m for m in out if m["status"]["utcTime"][:10] < until]
    return out


def match(match_id: int | str, day: str | None = None) -> dict:
    """Match page content. Always use /match/{id}: the slug URL ignores the #id fragment."""
    return page(f"/match/{match_id}", day)


def league_stat(league_id: int, season_id: int, stat: str, day: str | None = None) -> list[dict]:
    """A full season leaderboard from the league stats page, e.g. stat='_goals_prevented'."""
    data = page(f"/leagues/{league_id}/stats/season/{season_id}/players/{stat}/x", day)["data"]
    return [dict(player_id=r["id"], player=r["name"], team_id=r["teamId"], value=r["statValue"]["value"],
                 sub_value=(r.get("substatValue") or {}).get("value")) for r in data["statsData"]]


# ----------------------------------------------------------------------------- extraction helpers
def teams(m: dict) -> tuple[dict, dict]:
    home, away = m["header"]["teams"]
    return home, away


def player_stats(m: dict) -> list[dict]:
    """One flat dict per player who has stats in the match: id, name, team, goalkeeper flag and every stat value."""
    rows = []
    for p in (m["content"].get("playerStats") or {}).values():
        row = dict(player_id=p["id"], player=p["name"], team_id=p["teamId"], team=p.get("teamName"),
                   goalkeeper=bool(p.get("isGoalkeeper")))
        for group in p.get("stats", []):
            for key, v in group["stats"].items():
                row.setdefault(key, (v.get("stat") or {}).get("value"))
        rows.append(row)
    return rows


def shots(m: dict) -> list[dict]:
    return (m["content"].get("shotmap") or {}).get("shots") or []


def team_stats(m: dict) -> dict:
    """Full-match team stats keyed by FotMob's stat key, as {key: [home, away]} (strings as shown on the page)."""
    out = {}
    for group in m["content"]["stats"]["Periods"]["All"]["stats"]:
        for st in group["stats"]:
            if st.get("key") and st["stats"] and None not in st["stats"]:
                out.setdefault(st["key"], st["stats"])
    return out
