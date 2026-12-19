"""Turkey at EURO 2024: team shot map and Arda Güler's progressive passes.

Data: StatsBomb Open Data (competition 55, season 282), downloaded on first run into
$HALFSPACE_DATA_DIR/statsbomb (default <repo>/data, git-ignored).
Usage: python turkey_euro2024.py [--lang en|tr] [--out DIR]
"""
import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from halfspace import style as s  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from mplsoccer import Pitch, VerticalPitch  # noqa: E402

BASE = "https://raw.githubusercontent.com/statsbomb/open-data/master/data"
COMPETITION, SEASON, TEAM, PLAYER = 55, 282, "Turkey", "Arda Güler"
SET_PIECES = {"Corner", "Free Kick", "Throw-in", "Kick Off", "Goal Kick"}
BG, LINES = "#0f1923", "#8a99a8"  # this early piece predates the brand palette

TEXT = {
    "en": dict(shots="Turkey – EURO 2024 shots\n{n} shots · {g} goals · {xg:.1f} xG  (circle size = xG, red = goal)",
               passes="{p} – EURO 2024: open-play passes that move the ball forward\n"
                      "{c} completed open-play passes · {pr} progressive (blue) · {kp} shot assists (yellow)",
               foot="Attacking direction →  · Set pieces excluded"),
    "tr": dict(shots="Türkiye – EURO 2024 şutları\n{n} şut · {g} gol · {xg:.1f} xG  (daire boyutu = xG, kırmızı = gol)",
               passes="{p} – EURO 2024: açık oyunda ileri taşıyan paslar\n"
                      "{c} isabetli açık oyun pası · {pr} progresif (mavi) · {kp} şut pası (sarı)",
               foot="Hücum yönü →  · Duran toplar hariç"),
}


def fetch(rel: str) -> list:
    """Download a StatsBomb JSON file once and cache it locally."""
    path = s.DATA_DIR / "statsbomb" / rel
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(f"{BASE}/{rel}", path)
    return json.loads(path.read_text(encoding="utf-8"))


def load_events() -> list:
    matches = fetch(f"matches/{COMPETITION}/{SEASON}.json")
    ids = [m["match_id"] for m in matches
           if TEAM in (m["home_team"]["home_team_name"], m["away_team"]["away_team_name"])]
    return [e for i in ids for e in fetch(f"events/{i}.json")]


def is_progressive(e) -> bool:
    """Ends in the opponent half and at least 25% closer to the centre of goal (120, 40)."""
    (x, y), (ex, ey) = e["location"][:2], e["pass"]["end_location"][:2]
    d0 = ((120 - x) ** 2 + (40 - y) ** 2) ** 0.5
    d1 = ((120 - ex) ** 2 + (40 - ey) ** 2) ** 0.5
    return ex >= 60 and d1 <= 0.75 * d0


def shot_map(ev, t, lang, out):
    shots = [e for e in ev if e["type"]["name"] == "Shot" and e["team"]["name"] == TEAM
             and e["shot"]["type"]["name"] != "Penalty Shootout"]
    pitch = VerticalPitch(pitch_type="statsbomb", half=True, pitch_color=BG, line_color=LINES)
    fig, ax = pitch.draw(figsize=(8, 7))
    fig.set_facecolor(BG)
    for e in shots:
        goal = e["shot"]["outcome"]["name"] == "Goal"
        x, y = e["location"][:2]
        pitch.scatter(x, y, s=e["shot"]["statsbomb_xg"] * 900 + 40, ax=ax, c="#e30a17" if goal else "none",
                      edgecolors="#e30a17" if goal else "#cfd8dc", lw=1.4, alpha=0.9, zorder=3)
    goals = sum(e["shot"]["outcome"]["name"] == "Goal" for e in shots)
    xg = sum(e["shot"]["statsbomb_xg"] for e in shots)
    ax.set_title(t["shots"].format(n=len(shots), g=goals, xg=xg), color="w", fontsize=13)
    fig.text(0.5, 0.02, s.signature("StatsBomb Open Data", lang), ha="center", color=LINES, fontsize=9)
    fig.savefig(out / f"turkey_shot_map_{lang}.png", dpi=150, facecolor=BG)
    return len(shots), goals, round(xg, 2)


def pass_map(ev, t, lang, out):
    passes = [e for e in ev if e["type"]["name"] == "Pass" and e.get("player", {}).get("name") == PLAYER
              and "outcome" not in e["pass"] and e["pass"].get("type", {}).get("name") not in SET_PIECES]
    prog = [e for e in passes if is_progressive(e)]
    key = [e for e in passes if e["pass"].get("shot_assist") or e["pass"].get("goal_assist")]
    pitch = Pitch(pitch_type="statsbomb", pitch_color=BG, line_color=LINES)
    fig, ax = pitch.draw(figsize=(10, 7))
    fig.set_facecolor(BG)
    for lst, c in ((prog, "#4fc3f7"), (key, "#ffd54f")):
        pitch.arrows([e["location"][0] for e in lst], [e["location"][1] for e in lst],
                     [e["pass"]["end_location"][0] for e in lst], [e["pass"]["end_location"][1] for e in lst],
                     ax=ax, color=c, width=2, headwidth=5, alpha=0.85)
    ax.set_title(t["passes"].format(p=PLAYER, c=len(passes), pr=len(prog), kp=len(key)), color="w", fontsize=13)
    fig.text(0.5, 0.03, f"{t['foot']} · {s.signature('StatsBomb Open Data', lang)}", ha="center", color=LINES,
             fontsize=9)
    fig.savefig(out / f"arda_guler_passes_{lang}.png", dpi=150, facecolor=BG)
    return len(passes), len(prog), len(key)


def main():
    args = s.cli(__doc__.splitlines()[0])
    s.setup_fonts()
    out = s.out_dir(__file__, args)
    ev = load_events()
    print("shots, goals, xG:", shot_map(ev, TEXT[args.lang], args.lang, out))
    print("completed open-play passes, progressive, shot assists:", pass_map(ev, TEXT[args.lang], args.lang, out))


if __name__ == "__main__":
    main()
