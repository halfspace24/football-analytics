# Turkey at EURO 2024: shot map and Arda Güler's progressive passing

**Question.** Where did Turkey's chances come from at EURO 2024, and how much did Arda Güler drive the ball into dangerous areas from open play?

**Data.** [StatsBomb Open Data](https://github.com/statsbomb/open-data), EURO 2024 (competition 55, season 282), all five Turkey matches. Event JSON is downloaded on first run and cached locally (never committed).

**Method.**
- *Shot map:* every Turkey shot except penalty shoot-out kicks, on a half pitch. Marker area scales with StatsBomb xG; filled red markers are goals.
- *Progressive passes:* Arda Güler's completed open-play passes (corners, free kicks, throw-ins, kick-offs and goal kicks excluded). A pass is *progressive* if it ends in the opponent half and at least 25% closer to the centre of the goal than where it started. Shot assists and goal assists are drawn separately.

**Findings.**
- Turkey took **72 shots** worth **6.46 xG** and scored **8 goals** across five matches, finishing slightly above expectation.
- Güler completed **151 open-play passes**; **11** were progressive and **5** directly set up a shot. Most of his progressive and shot-creating passes start on the right side of the final third.

| Shot map | Güler's passes |
|---|---|
| ![Turkey shot map](figures/turkey_shot_map_en.png) | ![Arda Güler passes](figures/arda_guler_passes_en.png) |

Turkish versions: `figures/*_tr.png`.

**Reproduce.**
```bash
python analyses/01-turkey-euro-2024/turkey_euro2024.py --lang en
```

*Note: this was the first piece in the series and predates the Half Space visual identity, hence the different palette.*
