# 8. SkillCorner labels: what they measure

The analysis depends on three SkillCorner labels whose definition is not public. The documentation only says:
- `contested` is true if `contestLevel` is `average`, `plus` or `blocked`; the possible levels are `open`, `light`, `average`, `plus` and `blocked`.
- `blowby`: "whether the driver leaves his defender behind".
- `shotQuality`: shot quality score from 0 to 100.

So as not to use them as a black box, we checked them against our own tracking measures (`etiquetas.py`): **1,431 shots** and **659 drives** from the 10 games.

## 8.1 Own measures

**Shots**, in the release frame (`startFrame` of the shot = moment the ball is released):
- distance of the closest defender (of any defender of the defending team);
- closing speed: how much that defender has approached in the previous 0.5 s (12 frames), in feet per second;
- "in front": cosine of the hoop–shooter–defender angle (1 = the defender is right between the shooter and the hoop);
- defenders within 6 feet.

Our closest defender matches SkillCorner's `closestDefId` in **97 %** of shots.

**Drives**, at the start and at the end:
- separation between the ball handler and his defender;
- "advantage towards the hoop": defender's distance to the hoop minus ball handler's distance to the hoop (positive = the ball handler is ahead).

## 8.2 `contestLevel`

**Points per shot by level** (all shots of the 10 games):

| Level | Shots | Closest defender (median) | Accuracy | Points per shot | Quality |
|---|---|---|---|---|---|
| open | 301 | 6.0 feet | 55 % | 1.25 | 56 |
| light | 93 | 4.1 | 52 % | 1.11 | 52 |
| average | 395 | 4.5 | 42 % | 1.03 | 41 |
| plus | 593 | 2.8 | 37 % | 0.81 | 37 |
| blocked | 51 | 2.2 | 0 % | 0 | 35 |

**`average` mixes two different shots.** Expected points per shot in the show actions:

| Level | 2-pointer | Three-pointer |
|---|---|---|
| open | 1.33 | 1.20 |
| light | 1.25 | 1.09 |
| average | 0.83 | 1.08 |
| plus | 0.77 | 0.97 |
| blocked | 0.82 | 0.85 |

An `average` 2-pointer is worth the same as a `plus`; an `average` three is worth the same as a `light`. Two rules come out of this:
- **Phase 2:** the `average` three counts as an open shot.
- **Phase 1:** the well-defended shot remains `plus` or `blocked`. Alternatives were tested and the PoA does not change (see [07_poa.md](07_poa.md)).

**Can it be reproduced with the tracking?** Predicting whether a shot is `plus` or `blocked` with a logistic regression, validated leaving one game out:

| Variables | Accuracy | AUC |
|---|---|---|
| Only the distance of the closest defender | 70 % | 0.77 |
| + distance to the hoop (with interaction) | 70 % | 0.77 |
| + closing speed, "in front" and defenders nearby | 72 % | 0.79 |
| + shot type (catch, from the paint) | 73 % | 0.80 |

What weighs most is the defender's distance; next, that he is in front. Closing speed adds nothing.

**Equivalent rule** (the threshold that is most accurate by zone): well defended if the defender is within

| Zone (distance to the hoop) | Shots | Threshold | Accuracy |
|---|---|---|---|
| Less than 6 feet | 527 | 3.25 feet | 73 % |
| 6 to 22 feet | 400 | 3.75 feet | 66 % |
| More than 22 feet | 504 | 4.25 feet | 75 % |

About a quarter of the label depends on what the tracking does not see (hands, height, posture).

## 8.3 `blowby`

| | With `blowby` (149) | Without `blowby` (510) |
|---|---|---|
| Separation from the defender at the start | 4.2 feet | 5.3 |
| Separation at the end | 6.6 feet | 3.9 |
| Ends closer to the hoop than his defender | **85 %** | 42 % |

For drives from a screen: 81 % against 46 %.

The label measures what it says. But those drives end the same as the rest: shot near the hoop 41 % against 36 %, pass out 23 % against 29 %, turnover 4 % in both. **The advantage dies in the help.** That is why "he gets beaten" does not count as an advantage of the ball defender.

## 8.4 `shotQuality`

**Calibration** against real accuracy (quintiles, 1,358 shots with all the measures):

| Mean quality | Real accuracy |
|---|---|
| 22 | 20 % |
| 33 | 29 % |
| 39 | 36 % |
| 46 | 51 % |
| 74 | 73 % |

It works as an expected accuracy percentage. Correlation with making or missing: 0.40.

**What explains it** (linear regression, R²):

| Variables | R² |
|---|---|
| Distance to the hoop | 0.22 |
| + three-pointer | 0.24 |
| + defender's distance | 0.38 |
| + contest level | 0.49 |
| + shot type, catch, from the paint, dribbles | 0.56 |
| + "in front", defenders nearby, closing speed | 0.58 |

This supports using expected points (quality × shot value) as the PoA target.
