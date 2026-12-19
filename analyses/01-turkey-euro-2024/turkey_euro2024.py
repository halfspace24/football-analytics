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

TEXT = {
    "en": dict(shots_title="Turkey's shots", shots_sub="EURO 2024 · 5 matches · penalty shoot-outs excluded",
               cards=["Shots", "Goals", "xG"], legend="Circle size = xG  ·  filled = goal",
               pass_title="Arda Güler's forward passes", pass_sub="EURO 2024 · completed open-play passes",
               prog="Progressive passes", key="Passes leading to a shot", completed="completed open-play passes",
               foot="Attacking direction →  ·  set pieces excluded"),
    "tr": dict(shots_title="Türkiye'nin şutları", shots_sub="EURO 2024 · 5 maç · penaltı atışları hariç",
               cards=["Şut", "Gol", "xG"], legend="Daire boyutu = xG  ·  dolu daire = gol",
               pass_title="Arda Güler'in ileri pasları", pass_sub="EURO 2024 · isabetli açık oyun pasları",
               prog="Progresif pas", key="Şutla sonuçlanan pas", completed="isabetli açık oyun pası",
               foot="Hücum yönü →  ·  duran toplar hariç"),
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


def header(fig, title, sub):
    fig.add_artist(plt.Line2D([0.05, 0.09], [0.935, 0.935], transform=fig.transFigure, color=s.NEON, lw=4,
                              solid_capstyle="round"))
    fig.text(0.05, 0.85, title, color=s.TXT, fontsize=40, weight="bold")
    fig.text(0.05, 0.805, sub, color=s.MUT, fontsize=17)
    s.add_logo(fig)


def shot_map(ev, t, lang, out):
    shots = [e for e in ev if e["type"]["name"] == "Shot" and e["team"]["name"] == TEAM
             and e["shot"]["type"]["name"] != "Penalty Shootout"]
    goals = sum(e["shot"]["outcome"]["name"] == "Goal" for e in shots)
    xg = sum(e["shot"]["statsbomb_xg"] for e in shots)
    fig = plt.figure(figsize=(16, 9), dpi=100, facecolor=s.BG)
    header(fig, t["shots_title"], t["shots_sub"])
    for i, (val, lab) in enumerate(zip([str(len(shots)), str(goals), f"{xg:.2f}"], t["cards"])):
        y = 0.60 - i * 0.17
        fig.text(0.05, y, val, color=s.NEON if i == 1 else s.TXT, fontsize=60, weight="bold")
        fig.text(0.05, y - 0.04, lab, color=s.MUT, fontsize=18)
    ax = fig.add_axes([0.34, 0.09, 0.62, 0.69])
    pitch = VerticalPitch(pitch_type="statsbomb", half=True, pitch_color=s.BG, line_color=s.NEUTRAL_BAR, linewidth=2)
    pitch.draw(ax=ax)
    for e in shots:
        goal = e["shot"]["outcome"]["name"] == "Goal"
        x, y = e["location"][:2]
        pitch.scatter(x, y, s=e["shot"]["statsbomb_xg"] * 1400 + 60, ax=ax, c=s.NEON if goal else "none",
                      edgecolors=s.NEON if goal else s.MUT, lw=1.6, alpha=0.95 if goal else 0.8, zorder=3 + goal)
    fig.text(0.05, 0.08, t["legend"], color=s.MUT, fontsize=15)
    fig.text(0.955, 0.03, s.signature("StatsBomb Open Data", lang), color=s.MUT, fontsize=15, ha="right")
    fig.savefig(out / f"turkey_shot_map_{lang}.png", facecolor=s.BG)
    return len(shots), goals, round(xg, 2)


def pass_map(ev, t, lang, out):
    passes = [e for e in ev if e["type"]["name"] == "Pass" and e.get("player", {}).get("name") == PLAYER
              and "outcome" not in e["pass"] and e["pass"].get("type", {}).get("name") not in SET_PIECES]
    prog = [e for e in passes if is_progressive(e)]
    key = [e for e in passes if e["pass"].get("shot_assist") or e["pass"].get("goal_assist")]
    fig = plt.figure(figsize=(16, 9), dpi=100, facecolor=s.BG)
    header(fig, t["pass_title"], t["pass_sub"])
    ax = fig.add_axes([0.05, 0.1, 0.62, 0.66])
    pitch = Pitch(pitch_type="statsbomb", pitch_color=s.BG, line_color=s.NEUTRAL_BAR, linewidth=2)
    pitch.draw(ax=ax)
    for lst, col, z in ((prog, s.MUT, 2), (key, s.NEON, 3)):
        pitch.arrows([e["location"][0] for e in lst], [e["location"][1] for e in lst],
                     [e["pass"]["end_location"][0] for e in lst], [e["pass"]["end_location"][1] for e in lst],
                     ax=ax, color=col, width=2.5, headwidth=5, headlength=5, alpha=0.95, zorder=z)
    px = 0.72
    for y, val, lab, col in ((0.62, len(prog), t["prog"], s.TXT), (0.42, len(key), t["key"], s.NEON)):
        fig.text(px, y, str(val), color=col, fontsize=60, weight="bold")
        fig.text(px, y - 0.04, lab, color=s.MUT, fontsize=18)
    fig.text(px, 0.25, f"{len(passes)} {t['completed']}", color=s.MUT, fontsize=15)
    fig.text(0.05, 0.04, t["foot"], color=s.MUT, fontsize=15)
    fig.text(0.955, 0.04, s.signature("StatsBomb Open Data", lang), color=s.MUT, fontsize=15, ha="right")
    fig.savefig(out / f"arda_guler_passes_{lang}.png", facecolor=s.BG)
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
