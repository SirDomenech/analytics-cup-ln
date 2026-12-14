# Defensive roles in the show-coverage pick-and-roll: help, last and rebounding

Analytics Cup 2.0 · Basketball (Liga ACB 2025-26) · 10 SkillCorner games

## Question

Which defensive roles explain the shot quality conceded by a show-coverage pick-and-roll defence, and which of them should a defence reinforce? The goal of the defence is that the opponent does not score, so we measure the shot quality conceded above expectation.

## Data

We use only the SkillCorner tracking and event data provided for this competition: 10 ACB 2025-26 games. We do not use season aggregates, video or any other external data. The data are not included in the repository.

## Methods

**Residual (main criterion).** For each shot, the residual is the official shot quality (`shotQuality`) minus the expected shot quality. Expected quality comes from a linear model with contest level, distance, three-point flag and distance to the closest defender (R² = 0.50, 1,433 shots). A negative residual means the defence conceded less than expected.

**Roles.** Within each pick-and-roll with a pass, we define:
- **Help:** a defender not assigned to the receiver who comes within 6 feet of him between the pass and the shot.
- **Good help:** the help reaches 6 feet or less of the shooter 0.5 s before the shot, and its assigned attacker is not left open at the shot (another defender is within 6 feet of him).
- **Last:** the defender not assigned to the receiver who is closest to the basket at the shot, on the weak side, and within 6 feet of his assigned attacker.
- **Rebound advantage:** defenders minus attackers (excluding the shooter) within 10 feet of the basket at the moment of the shot.

**Rebounding.** For this role the criterion is the defensive rebound recorded for the shot, not the residual, because rebound advantage affects second-chance points rather than shot quality.

**Statistics.** P-values and confidence intervals use standard errors clustered by game. Match-level intervals come from resampling games (2,000 repetitions).

## Results

| Role | Sample | Effect | Statistics |
|---|---|---|---|
| Good help, strong side | 291 helps (48 good) | −4.8 points, controlling for distance | p = 0.08 |
| Good help, weak side | 264 helps (31 good) | −3.8 points, controlling for distance | p = 0.14 |
| Good help in show coverage | 329 shots with a pass (39 with good help) | −8.4 points | p = 0.009 |
| Last (revised rule) | 698 shots (92 with last) | +0.6 points, controlling for distance | p = 0.65 |
| Rebound advantage, all shots | 696 shots with a recorded rebound | OR = 1.61 per player | p < 0.001 |
| Rebound advantage, shots with a pass | 289 shots | OR = 1.93 per player | p = 0.001 |
| Rebound advantage, 6-foot radius | 696 shots | OR = 1.19 per player | p = 0.28 |

Good help in show coverage carries the strongest signal: shots with good help conceded about 8 points less than expected. Good help on either side points the same way without statistical significance. Last shows no effect in this sample.

For rebounding, each extra player in the paint area increases the probability of a defensive rebound. With zero advantage the defence wins the rebound in 61% of cases; with +2, in 75%.

Show coverage alone is not associated with fewer defensive rebounds once advantage is controlled (OR = 0.66, p = 0.21). Show/Under does not concede significantly less than Show/Over (−3.8 points, p = 0.20; 38 under shots).

## Limitations

- **Ten games.** These are trends to reinforce a defence, not conclusions about the league.
- **Association, not causation.** Good help and conceded quality are related; we do not show that one causes the other.
- **Residual and shooter quality.** The expected-quality model does not include shooter skill, so the residual may partly reflect who takes the shot.
- **Overlap.** The good-help definition includes the defender's distance to the shooter, which is already part of the expected-quality model.
- **Sample.** We only measure shots with a pass and an identifiable help. Ice, blitz and no-coverage cases are too rare to analyse.
- **Body size and posture are not measured.** The data include position and speed but not height or posture.

## Decisions taken after seeing results

Some definitions were adjusted after first results. We report them as such:
- **Passside:** the second definition (356 cases) replaced the first (46 cases).
- **Screener's defender recovery:** the second definition replaced the first, which gave a null result.
- **Last:** the rule changed from "weak side" to "weak side and within 6 feet of its attacker", because the first rule appeared in 40% of shots.
- **Rebound radius:** 10 feet was chosen after also looking at 6 feet, which is reported as a sensitivity check.

## Reproducibility

The notebook `analytics_cup_roles.ipynb` reproduces every figure in this document in Python.

Clean environment:
1. Install the dependencies with `pip install -r requirements.txt` (Python 3.11 or later).
2. Place the 10 game files in one folder and set `SC_DATA` to that path. File names must keep their original form (`{gameId}_dynamic_events*`, `{gameId}_tracking_data*`).
3. Run the notebook from top to bottom. It takes roughly 3–5 minutes.

Third-party libraries used: pandas, NumPy, SciPy, statsmodels and scikit-learn (all BSD-licensed), and Jupyter (BSD).
