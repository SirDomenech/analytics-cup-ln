# 7. PoA (points of attack)

## 7.1 What it is

The PoA of an advantage is **the points it adds to the action** compared with the same action without that advantage. The PoA of an action is the sum of the PoA of the advantages the offence wins in it.

It is used to put a price on each specific error ("a clean pass to the screener costs 0.28 points") and to compare errors that happen with very different frequencies.

## 7.2 Estimation (`poa.py`)

1. **Variables.** For each action, a 0/1 indicator for each type of advantage (role + reason) that appears at least once in its `secuencia`. Outcomes do not count (see [05_atribucion_y_desenlaces.md](05_atribucion_y_desenlaces.md)).
2. **Target: expected points of the action.** Quality of the first shot after the pick (`shotQuality` / 100 × 2 or 3) plus the made free throws of the possession from the pick. With no shot, 0.
   - Expected points are used rather than scored points to remove the luck of making or missing.
   - With scored points, the prediction improvement over the mean was 2 %; with expected points, 5 %. With scored points there were 2 advantages with a positive CI; with expected points, 4.
3. **Model: ridge regression** with an unpenalised intercept. All advantages enter at once, so each coefficient is the own effect of that advantage, discounting the ones it usually brings along. The penalty shrinks advantages with few cases towards 0.
4. **Penalty (λ)** chosen by leave-one-game-out cross-validation among 0, 1, 2, 5, 10, 20, 50 and 100. Chosen: **λ = 10**.
5. **95 % intervals:** resampling of games, 2,000 repetitions, seed 2026.
6. **Coefficients are not restricted to ≥ 0.** A negative one can be a clue: that is how we discovered that "he gets beaten" was not a real advantage.

## 7.3 Validation

Mean squared error predicting the expected points of each game from the rest:

| Model | Error |
|---|---|
| Mean only | 0.530 |
| Counting advantages | 0.503 |
| PoA | 0.504 |

The PoA predicts 5 % better than the mean, the same as counting advantages. A single action has a lot of luck, so **the PoA is for pricing each advantage, not for predicting**. The correlation between the PoA of each action and its expected points is 0.29.

## 7.4 Robustness to the well-defended shot criterion

The well-defended shot criterion in Phase 1 changes which actions are lost, and with them some advantages. Three were tested (`CRITERIO_TIRO`):

| Criterion | Rule | PoA clean pass | PoA Next | PoA Goalkeeper | PoA error |
|---|---|---|---|---|---|
| `nivel` (current) | `plus` or `blocked` | +0.28 | +0.31 | +0.24 | 0.504 |
| `nivel_tipo` | Also `average` for 2-pointers | +0.28 | +0.31 | +0.24 | 0.504 |
| `valor` | Expected points of the shot below the average of the 10 games | +0.29 | +0.31 | +0.23 | 0.503 |

**The PoA is practically identical with the three.** This makes sense: the PoA is measured on the expected points of the action, not on whether the phase is won or lost. The criterion only changes the Phase 1 success percentage.

## 7.5 Results

See the full table in [09_resultados.md](09_resultados.md). The four advantages with an interval clearly above 0:

| Advantage | Role | Times | PoA [95 % CI] |
|---|---|---|---|
| His attacker receives the pass out and attacks | Next | 23 | +0.31 [+0.04; +0.62] |
| Clean pass to the screener | Ball defender | 80 | +0.28 [+0.15; +0.41] |
| The ball handler assists from the paint | Screener defender | 6 | +0.25 [+0.01; +0.55] |
| The screener receives alone in the paint | Goalkeeper | 29 | +0.24 [+0.04; +0.49] |

## 7.6 Limits

- Rare advantages (fewer than 15 cases) have wide intervals; in the HTML they appear in italics.
- The PoA measures association within 10 games, not cause.
- The shot quality is SkillCorner's; it is calibrated (see [08_etiquetas_skillcorner.md](08_etiquetas_skillcorner.md)) but its formula is not public.
