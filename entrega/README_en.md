# Defending the show pick-and-roll: roles, phases and the price of each advantage

Analytics Cup 2.0 · Basketball (ACB 2025-26) · 10 SkillCorner games

## Question

When a defence shows on a pick-and-roll, where does it lose the action, who loses it, and how many points does each mistake cost? To answer this we turn a coach's whiteboard language (roles, phases and tasks) into rules measured with tracking, and put a price in points on each advantage the offence gains.

## Data

Only the SkillCorner data provided for the competition: 25 fps tracking and events from 10 ACB 2025-26 games. We analyse the 615 ball screens defended with a show; 608 have all five roles assignable. No external data is used.

## Framework

**Roles.** Besides the two 2-on-2 defenders (the ball handler's and the screener's), the other three defenders get a role at the moment of the screen:
- **Next:** the defender on the play side whose man is closest to the ball handler. Denies the pass to that side and his man's 1-on-1.
- **Goalkeeper:** the one closest to the line between the screener and the rim. Picks up the screener's roll.
- **Last:** the remaining one, on the weak side. Denies the pass behind the defence.

**Phases.**
1. **Phase 1 (2-on-2):** from the screen to the first pass out of the 2-on-2. The defence wins if the 2-on-2 dies, if it forces a well-defended shot, or if the receiver of the pass out gets nothing on his first action.
2. **Phase 2 (ball out):** until the advantage dies. The defence wins if there is no paint touch and no open shot (uncontested, or a three with average contest, which is worth the same).
3. **Phase 3 (shot):** the rebound. Outside the scope of this analysis.

**Tasks and advantages.** Each role has concrete tasks; when one fails, the offence gains an advantage. It only counts if the offence exploits it. For example, the screener's defender recovering late is only a failure if the screener receives alone, the Last has to step up to the roll, or the paint touch or open shot arrives while he is still far. The outcome itself (shot, paint touch, open shot) is not counted as an advantage: it is used to tell who conceded it.

**PoA (points of attack).** Each type of advantage is worth the points it adds to the action compared with the same action without it. It is estimated with a ridge regression of the action's expected points (SkillCorner shot quality × 2 or 3, plus free throws made) on all advantages at once. The penalty is chosen with leave-one-game-out cross-validation.

**Statistics.** Errors clustered by game and 95 % intervals from a game bootstrap (2,000 resamples).

## Results

**1. The show holds two times out of three in the 2-on-2, but struggles once the ball is out.** The defence wins Phase 1 in 67 % of screens and Phase 2 in only 44 %. Overall, 281 of 608 actions (46 %) end with a clear offensive advantage.

**2. The show is lost through the pass to the screener, not by turning the corner.**

| Advantage | Role that fails | Times | PoA (points) [95 % CI] |
|---|---|---|---|
| His man receives the pass out and attacks | Next | 23 | **+0.31** [+0.04; +0.62] |
| Clean pass to the screener | Ball defender | 80 | **+0.28** [+0.15; +0.41] |
| Ball handler assists from the paint | Screener's defender | 6 | **+0.25** [+0.01; +0.55] |
| Screener receives alone in the paint | Goalkeeper | 29 | **+0.24** [+0.04; +0.49] |
| Pass behind the defence | Last | 10 | +0.20 [−0.05; +0.41] |
| Ball handler turns the corner of the screen | Screener's defender | 60 | +0.06 [−0.08; +0.19] |
| Screener's defender does not recover in time | Screener's defender | 58 | +0.12 [−0.01; +0.25] |

The clean pass to the screener is the most frequent mistake with a clear cost: besides adding 0.28 points, it lowers Phase 1 success from 69 % to 52 % (p = 0.004). Turning the corner, on the other hand, is worth almost nothing on its own. Help-side failures (Next, Goalkeeper) happen less often but cost as much or more. PoA is the same under three different definitions of a well-defended shot: it does not depend on that choice.

**3. Advantages snowball.**

| Offensive advantages in the action | Actions | Defence wins | Expected points per action |
|---|---|---|---|
| 0 | 381 | 65 % | 0.63 |
| 1 | 150 | 39 % | 0.89 |
| 2 | 53 | 32 % | 1.14 |
| 3 or more | 24 | 8 % | 1.13 |

Breaking the show forces a defender from outside the 2-on-2 to help (+43 percentage points, p < 0.001), and each extra link the offence wins adds 0.26 points (p = 0.008). Losing Phase 2 costs +0.64 points per action (p = 0.001).

**4. The chain forks at the catch.** Every 5 more feet of space at the catch of the pass out raise the open shot by 20 percentage points and lower the paint touch by 16. The open shot is the worst outcome: +0.72 points per action (p = 0.003).

**5. Arriving late is not a failure if nobody punishes it.** When the screener's defender recovers late and the offence does not exploit it, the defence loses Phase 2 27 % of the time; when it does, 83 %.

## What the SkillCorner labels measure

The analysis relies on three SkillCorner labels with no public definition. We checked them against our own tracking measures (1,431 shots and 659 drives):
- **Contest level** (decides whether a Phase 1 shot is well defended: `plus` or `blocked`). The closest defender's distance, whether he is between the shooter and the rim, and the shot type reproduce it in 73 % of cases (AUC 0.80 on unseen games).
- **Blowby.** In 85 % of cases the ball handler ends closer to the rim than his defender (42 % without the label). But those drives end like the rest, so we do not count them as an advantage.
- **Shot quality.** It is calibrated: shots with an average quality of 22 go in 20 % of the time, and those with 74, 73 %.

## Limitations

- **Ten games.** These are trends to coach the defence, not league-wide conclusions. The PoA of rare advantages (fewer than 15 cases) is imprecise.
- **Association, not causation.**
- **Exploratory rules.** Several rules were set after seeing the data (among them, which shot counts as well defended and when an advantage is exploited). P-values should be read as exploratory.
- **Circularity in Phase 2.** Phase 2 tasks are defined by the paint touch or the open shot, as is the failure of the phase. They are used to assign responsibility, not as evidence.
- **PoA prices, it does not predict.** It predicts the expected points of unseen games only 5 % better than the mean, because a single action carries a lot of luck.
- **We do not measure hands, height or posture.**

## Reproducibility

The scripts are in `analisis_marco/` and use Python 3.11 with pandas, numpy and scipy. Tracking is not in the repository; download it from SkillCorner Open Data.

```
py -3.11 marco_pipeline.py <events> <tracking> <out>        # roles, phases, tasks, advantages
py -3.11 poa.py <events> <out>/shows_roles_fases.csv <out>
py -3.11 estadistica.py <out>/shows_roles_fases.csv
py -3.11 fase2_profundo.py <events> <tracking> <out>/shows_roles_fases.csv
py -3.11 cadena.py <events> <tracking> <out>/shows_roles_fases.csv <out>/shows_roles_fases_fase2.csv
py -3.11 etiquetas.py <events> <tracking> <out>
py -3.11 red_ventajas.py <events> <out>/shows_roles_fases.csv red_ventajas.html <out>/poa_coeficientes.csv
```

The full rules and all results are in `marco_teorico.md` (section 9) and, with full procedural detail and the decision log, in the `documentacion/` folder (both in Spanish). The interactive diagrams are `analisis_marco/red_ventajas.html` (advantage network by phase, with PoA) and `analisis_marco/flujo_ventajas.html` (who fails first and how the defence loses).

The notebook `analytics_cup_roles.ipynb` reproduces every figure in this document by calling those scripts (`executed_roles.ipynb` is the executed version). Set the tracking folder with the `SC_TRACKING` environment variable; intermediate results are written to `resultados/`.
