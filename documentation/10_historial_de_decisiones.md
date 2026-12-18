# 10. Decision history

This document records, in order, how the analysis was built: what was decided, why and what effect it had. It serves to know which rules were fixed after seeing data (and to read the p-values as exploratory) and to avoid repeating paths already discarded.

## Starting point

The previous analysis (still in `submission/analytics_cup_roles.ipynb`) measured roles with a different logic: shot-quality residual, "good help", "last" and rebound advantage. We decided to redo it from a coach's theoretical framework: roles, phases and tasks.

## Stage 1: defining the framework

| # | Decision | Why |
|---|---|---|
| 1 | Roles: Next (next defender to the ball), Goalkeeper (collects the drop), Last (opposite side) | It is the language in which show defence is coached. |
| 2 | Side of the play = where the ball handler would go if he uses the screen | It defines what the "strong side" is for the Next. |
| 3 | The Next always on the side of the play; if there is none, "without Next" | Better to admit there is no Next than to force one. |
| 4 | Without Next, the Last is the closest to the hoop; ties (< 1 foot) go to the closest to the hoop | Simple and defensible rule. |
| 5 | Phase 1 = 2v2 up to the first pass out; Phase 2 = ball out; Phase 3 = shot and rebound | Each phase has a different defensive objective. |
| 6 | Phase 1 is lost if the receiver of the pass out shoots, gets past, triangulates or passes to the corner on the side | "The ball must not reach the corner nor be triangulated; either he keeps it himself, or it goes back to the ball handler". |
| 7 | Phase 2 ends when the advantage dies (back to the ball handler, corner without continuation, shot, turnover, new pick) | The advantage has to be able to die. |
| 8 | Show only | It is the coverage with enough data. |

## Stage 2: first version of the analysis

| # | Decision | Effect |
|---|---|---|
| 9 | The hoop is taken from the tracking, not from the events (which are normalised and have the y axis inverted) | Distances to the hoop stopped coming out at about 60 feet. |
| 10 | The side of the play is measured 1 s before the pick | Picks without Next: from 165 to 214; more stable side. |
| 11 | The Next cannot be the defender of an attacker in the corner (instead of setting a maximum distance) | More coherent Next. |
| 12 | Screener defender's task: the ball handler must not cross the vertical line of the screen towards the screen side, nor advance towards the hoop, nor be able to make the direct pass to the screener | The show is done so that the ball does not advance towards the screen side. |
| 13 | The screener defender failed too much (77 % following the ball; 62 % following the ball handler) | Changed to: crosses the line **and** drives off the screen (`drive` with `category = pick`) or passes to the screener. Failure in 137 of 608. |
| 14 | Phase 2, "holding the 1v1" for all roles: his attacker touches the paint dribbling | The Next only fails if he is beaten, not for any reception. |
| 15 | Drop: before the screener defender recovers it is the Last's fault; after, the screener defender's | The Last has to hold that space until he arrives. |
| 16 | Paint touches with no responsible: their origin was analysed. If it comes from a pass by the ball handler, it is the fault of whoever let him get there in Phase 1 | Paint touches with no responsible were reduced. |

## Stage 3: statistics, Phase 2 and snowball

| # | Decision | Effect |
|---|---|---|
| 17 | Errors clustered by game and CI by resampling games | Actions from one game are not independent. |
| 18 | Phase 2 tasks are circular: they are not tested, only attributed | Avoids "perfect" results by construction. |
| 19 | Phase 2 is validated with its consequences (points, fouls, shots) | The Phase 2 failure costs +0.38 points. |
| 20 | Phase 2 failure = paint touch **or** open shot | The open shot is the worst outcome (+0.72 points). |
| 21 | Snowball thesis: one advantage leads to another | Broken show → forced help → distance at reception → touch or open shot → points. |
| 22 | First responsible = the first failure of the whole action | Removes noise: blames whoever opens the chain. |
| 23 | They break the screen and the ball handler shoots: screener defender. Basket on the continuation: Goalkeeper. Pass to the corner on the side: Next; behind: Last | Attribution rules for the closings. |
| 24 | The rules are frozen (section 9 of `marco_teorico.md`, version 1) | F1 success 45 %, F2 60 %, 380 of 608 actions with a failure. |

## Stage 4: counting all advantages and measuring better (version 2)

| # | Decision | Why / effect |
|---|---|---|
| 25 | Count all the advantages of the action, not only the failure | To see the snowball in a network of advantages. |
| 26 | "Does not recover in time" by degrees: it is only a failure if it is used | "If you arrive late but there is no advantage, the defence has won". It went from 97 to 35 (+10 in short Phase 2s). Late with no cost: the defence loses F2 only 16 %. |
| 27 | Separate advantage and outcome | Before, with 0 advantages the defence almost never lost: it was circular. |
| 28 | "Wins the line" and "clean pass" only count if they are used | Clean pass: 85 of 112 used. |
| 29 | Phase 2s shorter than 1.5 s: measured at the decisive moment; otherwise neutral | 87 actions had no measure. |
| 30 | "Wins the line" only if the ball handler shoots or forces help (not through the pass to the screener, which is already a ball defender failure) | Avoids counting the same advantage twice. 137 → 60. |
| 31 | Contested shot in Phase 1 = defence success | 86 % of the defeats without an advantage were low-quality contested shots. |
| 32 | Contested = only `plus` or `blocked`; `average` is a failure | `average` leaves 1.03 points per shot, at the level of the average shot. F1 success: 45 % → 67 %. |

## Stage 5: PoA

| # | Decision | Why / effect |
|---|---|---|
| 33 | PoA: the coefficient of each advantage = points it adds, with ridge over all advantages at once and a penalty chosen by cross-validation by game | Puts a price on each specific action. |
| 34 | The PoA is shown per specific action, not per role | "I did not mean the role so much as the specific action". |
| 35 | Coefficients are not restricted to ≥ 0 | A negative one can be a clue; it is investigated before forcing it. |
| 36 | The PoA target moves from real points to expected points | Removes the luck of making or missing: prediction improves from 2 % to 5 % and there are 4 advantages with a positive CI instead of 2. |
| 37 | "He gets beaten" (`blowby` of the ball defender) stops being an advantage | 11 of 12 actions without points; the tracking confirms he gets past, but the advantage dies in the help. |

## Stage 6: SkillCorner labels and shots

| # | Decision | Why / effect |
|---|---|---|
| 38 | Check `contestLevel`, `blowby` and `shotQuality` against the tracking | Stop depending on labels without a public definition (see [08_etiquetas_skillcorner.md](08_etiquetas_skillcorner.md)). |
| 39 | Test three well-defended shot criteria in Phase 1 | The PoA does not change with any: it is robust. `plus`/`blocked` is kept. |
| 40 | In Phase 2, the `average` three counts as an open shot | It is worth the same as a `light` (1.08 against 1.09 expected points). |
