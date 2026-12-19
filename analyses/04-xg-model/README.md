# Building an expected-goals (xG) model from scratch

**Question.** How close can a simple, transparent model get to a commercial xG model, and which features of a shot matter most once distance and angle are accounted for?

**Data.**
- [StatsBomb Open Data](https://github.com/statsbomb/open-data): every available 2015-16 match from the Premier League, La Liga, Serie A, Ligue 1 and Bundesliga (1,551 matches).
- 38,309 non-penalty shots (open play and direct free kicks), 9.5% of them goals. Penalties are left out because their conversion rate is close to constant and would inflate every metric.
- `build_shots.py` downloads the event files, keeps the shots and writes one tidy row per shot to `data/processed/statsbomb_shots.csv` (git-ignored). Each row also carries StatsBomb's own xG, used only as a benchmark, never as a feature.

**Features.**

| Group | Feature | Notes |
|---|---|---|
| Geometry | distance to the centre of the goal (log), visible goal angle, plus cubic splines of both | the core of every xG model |
| Shot | header, technique (volley, lob, acrobatic), first-time, direct free kick | |
| Context | play pattern (regular, counter, set piece, throw-in), under pressure, one-on-one | |
| Freeze frame | defenders inside the triangle between the ball and the posts, goalkeeper distance from goal, goalkeeper inside that triangle | from the player positions StatsBomb records at the moment of each shot |

**Method.**
- Two logistic regressions (scikit-learn): a **geometry** model (distance, angle, header) and a **full** model with all features above.
- Train/test split **by match** (75/25), so shots from the same game never appear on both sides. Five-fold grouped cross-validation on all shots gives the spread of each metric.
- Metrics: log loss (the main one, since xG is a probability), Brier score, ROC AUC, and a calibration curve on held-out matches.

**Results.**

| Model | Log loss | Brier | ROC AUC | Log loss, 5-fold CV |
|---|---|---|---|---|
| Constant (league conversion rate) | 0.324 | 0.090 | 0.500 | |
| Geometry model | 0.275 | 0.079 | 0.783 | 0.269 ± 0.008 |
| **Full model** | **0.261** | **0.075** | **0.811** | **0.253 ± 0.006** |
| StatsBomb xG (benchmark) | 0.255 | 0.073 | 0.821 | 0.248 ± 0.006 |

*Held-out test set: 9,437 shots from 388 matches. CV shows mean ± standard deviation across folds.*

*How to read the metrics.* ROC AUC is the share of (goal, non-goal) shot pairs in which the model gives the goal the higher xG: 0.5 is a coin flip, 1.0 is perfect. It only checks ranking, so calibration (are 20% chances scored about one time in five?) is checked separately below. Log loss and Brier score measure the error of the probabilities themselves; lower is better.

- Distance, angle and body part alone take the model most of the way. Adding context and freeze-frame features closes about **three quarters of the remaining log-loss gap** to StatsBomb's model (74% on the test set, 77% in cross-validation).
- On the test set the two models agree closely: correlation **0.91** shot by shot.
- Calibration is good across the range. Both models slightly under-predict the test set (940 goals against 876 for ours and 853 for StatsBomb's), because those matches converted above the long-run rate (10.0% against 9.5%).
- For the same shot from the penalty spot (0.18 xG), the model gives **0.25** if it is one-on-one, **0.24** with no defender in the way, **0.13** with two defenders in the way and **0.06** for a header.

| Calibration | Same shots, two models |
|---|---|
| ![Calibration](figures/xg_calibration_en.png) | ![Our xG vs StatsBomb xG](figures/xg_vs_statsbomb_en.png) |

| Where xG lives | Same spot, different shot |
|---|---|
| ![xG surface](figures/xg_surface_en.png) | ![Context effects](figures/xg_context_effects_en.png) |

**Limitations.**
- One season (2015-16) from leagues that have changed since; the model should be re-checked on recent data before being applied to current matches.
- StatsBomb's freeze frames show positions, not velocities or the goalkeeper's set position, so pressure on the shooter is only captured as a yes/no flag.
- No player or team effects: the model rates the chance, not the finisher. That is intentional, since finishing skill is what xG is used to measure.
- Logistic regression is easy to read but cannot capture every interaction (for example headers from crosses at different heights). A gradient-boosted model would likely close part of the remaining gap at some cost in readability.

**Reproduce.**
```bash
python analyses/04-xg-model/build_shots.py            # ~1,550 match files, about 2 minutes; add --no-cache to keep disk use low
python analyses/04-xg-model/xg_model.py --lang en     # trains, evaluates, writes figures/ and metrics.json
python analyses/04-xg-model/xg_model.py --lang tr
```
Every number above is in `metrics.json`. Turkish figures: `figures/*_tr.png`.
