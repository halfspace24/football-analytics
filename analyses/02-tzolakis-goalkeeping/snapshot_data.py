"""Read the cleaned FotMob snapshot written by build_snapshot.py (display names live here, not in the data)."""
from pathlib import Path

import pandas as pd

SNAPSHOT = Path(__file__).resolve().parent / "snapshot"
SHORT_NAME = {"Alisson Becker": "Alisson", "Emiliano Martínez": "E. Martínez"}
SHORT_CLUB = {"Brighton and Hove Albion": "Brighton", "Brighton & Hove Albion": "Brighton",
              "AFC Bournemouth": "Bournemouth"}


def short_name(full: str) -> str:
    return SHORT_NAME.get(full, full.split()[-1])


def short_club(name: str) -> str:
    return SHORT_CLUB.get(name, name)


def goalkeepers() -> pd.DataFrame:
    """Season totals, sorted by goals prevented; adds `name` (display) and `club`."""
    d = pd.read_csv(SNAPSHOT / "goalkeepers.csv")
    d["name"] = d.player.map(short_name)
    d["club"] = d.team.map(short_club)
    return d.sort_values("goals_prevented", ascending=False).reset_index(drop=True)


def hull_matches() -> pd.DataFrame:
    d = pd.read_csv(SNAPSHOT / "tzolakis_matches.csv")
    d["opponent"] = d.opponent.map(short_club)
    return d.sort_values("date").reset_index(drop=True)


def ordinal(n: int, lang: str) -> str:
    if lang == "tr":
        return f"{n}."
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
