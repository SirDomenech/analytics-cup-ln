# 6. Statistical methods

## 6.1 Unit of analysis and dependence

The unit is the pick (the action). Actions from the same game are not independent (same teams, same players, same refereeing), so **all errors are clustered by game**. With only 10 clusters those errors are imprecise, which is why we also give intervals by resampling games.

## 6.2 Model for one task (`estadistica.py`)

Linear probability model:

phase success = a + b · (task fails)

- `b` is the difference in success between failing and fulfilling, in percentage points.
- **Errors clustered by game (CR1)**, with a correction for the number of clusters. The p-value comes from a t distribution with G − 1 = 9 degrees of freedom (`ols_cluster`).
- **95 % CI by resampling games** (`bootstrap_partidos`): 2,000 repetitions with seed 2026, resampling whole games with replacement.

The **joint model** puts all the non-circular tasks in at once (without Next, because it only exists in 394 picks).

## 6.3 Circularity

A task is **circular** if its failure is part of the definition of the phase failure. This happens with almost all Phase 2 tasks: losing the 1v1 implies a paint touch, and the touch is the failure. No statistical test is run for those tasks, because a huge difference would always come out by construction. They are used only for attribution.

The graded recovery is also circular: "late and used" is defined in part by the touch or the open shot.

## 6.4 Consequences in points (`fase2_profundo.py`)

For Phase 2 the real consequences are measured, which are not circular:
- `pts_total`: points of the action (first shot after the pick plus made free throws of the possession from Phase 2);
- `xp`: expected points of the shot (`shotQuality` / 100 × 2 or 3);
- `falta` (foul) and `hay_tiro` (there is a shot).

Actions with and without a failure are compared with the same model (clustered errors and resampling). Positions at the start of Phase 2 are also examined (distances of each role to his attacker and to the hoop), with the effect expressed per 5 feet.

## 6.5 Snowball (`cadena.py`)

Links, each tested separately on the 311 plays with a Phase 2:

0. **Broken show:** in Phase 1 the ball defender or the screener defender fails.
1. **Forced help:** some defender from outside the 2v2 (Next, Goalkeeper, Last, no role) gets within 6 feet of the ball handler or the screener between the pick and the pass out. The tracking is sampled every 5 frames (0.2 s).
2. **Distance at reception:** distance of the closest defender to the receiver of the pass out.
3. **Paint touch, open shot, foul.**
4. **Points of the action.**

We also test "each additional link the offence wins → points".

## 6.6 Phase 1 tasks against points

Since Phase 1 success depends on the well-defended shot criterion, each Phase 1 task is also measured against the points of the action (first shot plus free throws from the pick).

## 6.7 Reading the p-values

Many rules were fixed after seeing the data (see [10_historial_de_decisiones.md](10_historial_de_decisiones.md)). The p-values should be read as **exploratory**: they indicate which effects are large and stable across games, they do not confirm hypotheses fixed in advance.
