# Theoretical framework: defending the direct pick-and-roll with a show

> Working document. **The current version of the rules and results is in section 9 (frozen rules).** Sections 5 to 8 record the process: their figures correspond to earlier versions of the rules.

**Scope:** this framework applies only to the defence of the direct pick-and-roll with a **show**, which is the coverage for which we have enough data in the 10 SkillCorner games. Other coverages (ice, blitz, drop) are left out.

## 1. Defensive roles

| Role | Type | Main task |
|---|---|---|
| **Ball defender** | On ball | Hedge and plug. Muddy the passing line. Hold the 1v1. |
| **Screener defender** | On ball | Stop the advance (the ball does not cross the screen line) and recover. |
| **Next** | Off ball | Deny the skip pass. Deny the extra pass, hold the 1v1 and muddy the triangulation. |
| **Goalkeeper** | Off ball | Collect the drop at a considerable height. Achieve the recovery if the ball reaches the corner. |
| **Last** | Off ball | Goalkeeper of the opposite side. Rotate over if the ball reaches the corner. |

### Assignment of the off-ball roles

**Conceptual definition:**
- **Next:** the next defender to the ball.
- **Goalkeeper:** whoever collects the drop.
- **Last:** the one on the opposite side.

**Measurable rule:** at the moment of the pick, among the three defenders who defend neither the ball handler nor the screener:
1. **Side of the play:** the side the ball handler should go towards if he uses the screen, according to the orientation of the screen (on which side of the ball handler the screener is placed). It is fixed by the placement, not by what the ball handler does afterwards: if he rejects the screen, the side of the play does not change. It also applies to central screens.
2. **Next:** the defender whose attacker is closest to the ball handler, at passing distance. The Next is **always on the side of the play**. A defender on the opposite side cannot be Next, even if his attacker is the closest to the ball.
3. **Goalkeeper:** of the two remaining, the one closest to the line between the screener and the hoop (the drop line).
4. **Last:** the one left, on the opposite side.

**Ties:** if two defenders qualify for the same role (Next or Goalkeeper) at similar distances, the role goes to the one **closest to the hoop**. There is a tie when the difference in distance is **less than 1 foot**.
**No defender on the side of the play:** if the three off-ball defenders are on the opposite side, there is no Next. The play is not discarded: it is recorded as **"without Next"** and analysed all the same. The Goalkeeper is assigned according to step 3. Of the two left, the **Last is the one closest to the hoop**. The third is left with **no role** in that play.

**Measuring the side of the play:** SkillCorner's pick file (`docs/picks.md`) has no orientation or side field. It is computed from the tracking: the position of the screener relative to the ball handler **1 second before the pick** (see section 5).

## 2. Phases

### Phase 1. Pick (2v2)

**Objective:** deny circulation after the 2v2 and delay the finish.

**Defensive success in Phase 1.** The defence wins the phase if one of these two things happens:
- **A. The 2v2 dies:** there is no pass out of the 2v2 and no finish (shot by the ball handler or the screener). The offence has to reorganise.
- **B. The pass out arrives neutralised:** there is a pass out of the 2v2, but the receiver gains no advantage or the circulation does not continue.

The offence wins the phase if it finishes inside the 2v2, or if the pass out generates an advantage that continues the circulation.

**Not gaining an advantage:** the receiver does not shoot and does not get past his defender with the ball. Measure: the defender stays between the receiver and the hoop.

**The circulation does not continue:** the ball does not reach the corner on the side it is heading to, nor is it triangulated to put it in the screener's hands. That is, either the receiver keeps it or it goes back to the ball handler of the pick.

**When B is evaluated.** There is no fixed time window. B is evaluated with the first action of the receiver of the pass out of the 2v2, and closes as soon as the receiver no longer has the ball:
- **The offence wins** if the receiver shoots, gets past his defender, passes to the corner on the side the ball is heading to or triangulates with the screener.
- **The defence wins** if the receiver gives the ball back to the ball handler of the pick, or if his possession ends without any of the previous actions.

If the receiver passes to any other player (opposite side, a player outside the play), Phase 1 counts as a **defensive success**. The defence has already covered the offence's first options: the ball handler's 1v1, the pass to the screener and the pass to the next player to triangulate. What happens afterwards is evaluated in **Phase 2**.

| Role | Task |
|---|---|
| Screener defender (on ball) | Make sure the ball does not cross the screen line. |
| Ball defender (on ball) | Muddy the passing line to the short roll. Hold the 1v1. |
| Next (off ball) | Deny the skip pass. |
| Last (off ball) | Deny the passing line behind. |
| Goalkeeper (off ball) | Collect the drop at a considerable height. Deny or muddy the short-roll reception. |

**Task fulfilment in Phase 1.** Each role **fails** its task if the following happens:

| Role | Fails if… |
|---|---|
| Screener defender | The ball handler crosses the screen line horizontally (goes to the other side of the screener, in the direction he is heading) **and also** advances towards the hoop or can make the direct pass to the screener. |
| Ball defender | There is a clean pass to the screener (short roll) or the ball handler gets past him in the 1v1. |
| Next | There is a direct pass to the corner, without going through the Next's attacker. Or the Next's attacker receives and shoots or gets past him in the 1v1. |
| Last | There is a pass behind the defence. |
| Goalkeeper | The screener receives with space near the hoop. |

The specific measures of each task and their results are in section 5.

### Phase 2. Ball out of the action (collective context)

**Start of the phase:** the first pass out of the 2v2, that is, a pass from the ball handler or the screener to a player who does not take part in the pick. A pass between the ball handler and the screener (for example, to the short roll) does not open Phase 2: play continues in Phase 1.

**Objective:** deny the paint touch.

**Paint touch:** the ball enters the area, dribbled or with a pass to a player who is inside.

**Defensive success in Phase 2.** If there is a paint touch, the defence fails, even if there is no shot. If the action ends without a paint touch, the defence wins the phase.

**End of Phase 2.** The phase ends when the advantage dies, not after a time or a number of passes. If the offence makes five passes and shoots, it is already another action. The advantage dies when:
- the ball reaches a corner (either) and has no continuation, or
- the ball goes back to the ball handler of the pick.

**No continuation in the corner.** It is evaluated with the first action of the player who receives in the corner:
- **There is a continuation** if he shoots, gets past his defender, enters the paint dribbling or passes it inside.
- **There is no continuation** if he keeps the ball, returns it outside or passes it to the perimeter. In that case Phase 2 ends.

| Role | Task |
|---|---|
| Screener defender | Recover. |
| Next | Deny the pass to the corner and the inside triangulation. Hold the 1v1. |
| Last | Collect the drop. |
| Goalkeeper | Possible 1v1 in the corner. |

**Swap of functions between Goalkeeper and Last.** It is an intended rotation. When the ball leaves the action, the Goalkeeper leaves the drop and goes out to the corner, and the Last takes over collecting the drop. This way, the protection of the hoop is not left empty when the Goalkeeper goes out.

### Phase 3. Shot (rebound)

**Objective:** change of possession without a basket.

**Defensive success in Phase 3.** After a missed shot, the defence wins the phase if it gets the **defensive rebound** or a **baseline inbound in its favour**.

**Defensive failure.** Basket, offensive rebound or inbound in favour of the offence.

**Collective positioning:** measured with the **rebound advantage**, which is the number of defenders minus the number of attackers (not counting the shooter) within 10 feet of the hoop at the moment of the shot.

**Sample.** The action after each pick: the first shot after the pick, if it comes before another pick, without a foul. It is the same pick → shot link used by phases 1 and 2. Script: `framework_analysis/rebote_show.py`.

**Defensive rebound measure.** To separate the rebound from the basket and the foul, only the missed shot is measured:
- **DRB%** = defensive rebounds / (defensive rebounds + offensive rebounds).
- **ORB%** = 100 − DRB%.
- **Outside the sample:** baskets, shots with a foul and shots without a recorded rebound.
- **Intervals:** resampling of games (2,000 repetitions). Minimum of 15 missed shots per group to give a figure.

#### Sample funnel

| Coverage | Basket | Foul | Defensive rebound | Offensive rebound | No rebound recorded | Total |
|---|---|---|---|---|---|---|
| Show | 155 | 25 | 111 | 49 | 27 | 367 |
| Rest | 203 | 35 | 183 | 64 | 29 | 514 |

#### Show versus the other coverages

Question: do show defences have a lower DRB% than other approaches?

| Group | DRB% | ORB% | Missed shots | Games |
|---|---|---|---|---|
| Show | 69.4 % | 30.6 % | 160 | 10 |
| Rest of coverages | 74.1 % | 25.9 % | 247 | 10 |
| Difference (show − rest) | −4.7 pp [−14.1; +4.6] | — | — | — |

By distance, unadjusted:

| Band | Show | Rest |
|---|---|---|
| Close (<10 feet) | 69.6 % (46) | 69.7 % (76) |
| Mid (10–22 feet) | 69.0 % (29) | 72.7 % (55) |
| Three-pointer | 69.0 % (84) | 78.8 % (113) |

**Reading**
- The difference goes in the direction of the hypothesis, but the interval includes 0. There is no evidence that the show rebounds worse.
- The biggest gap is in threes (−9.8 pp). It is the cell with the most weight and the one we can interpret least without adjusting: it may come from the shot mix and not from the defence.
- Close to the hoop, the DRB% is practically the same.
- The rest of the coverages is mostly *soft* (369 actions) and *switch* (130), so the comparison averages two different approaches.

#### Within the same type of pick

Type of pick: `locationType` of the pick (*middle*, *wing* or *stepUp*). Script: `framework_analysis/rebote_tipo.py`. The DRB% of the rest is recomputed with the weight of each type that the show has.

| Measure | Value |
|---|---|
| DRB% show | 69.4 % |
| DRB% rest, standardised to the show's pick type | 73.7 % |
| Difference (show − rest) | −4.3 pp [−14.3; +5.3] |

| Type | DRB% show | Show shots | DRB% rest | Rest shots |
|---|---|---|---|---|
| Middle | 69.2 % | 91 | 75.2 % | 165 |
| Wing | 66.7 % | 48 | 70.4 % | 54 |
| StepUp | 76.2 % | 21 | 75.0 % | 28 |

**Reading**
- The pick type does not explain the difference: unstandardised it was −4.7 points and, with the weight by type, −4.3.
- In *middle* and *wing* the show rebounds somewhat worse (−6.0 and −3.7 points). In *stepUp* there is no difference (+1.2).
- No difference by type separates from chance on its own: with 21 to 165 shots per group, the intervals are very wide.

**What is not claimed**
- It is not claimed that the show causes less defensive rebounding.
- No responsibility is attributed to any role in the rebound.
- No control for distance or shot quality.
- Other classifications of the pick (zone or side of the play) might give a different result; they have not been tested.

**Open question.** Does the difference persist within the same pick type and the same shot distance? With 10 games that comparison runs out of reliable sample.

**Limitations.** 10 games; a single ACB season; association, not cause. The rebound is not yet integrated as a link of the snowball in section 8.

## 3. Open points

- **Decided: redo the analysis according to this framework.** The table in section 4 stays as a reference for what the previous analysis measured.
- **Screener defender:** resolved (see section 5).

## 4. Correspondence with the previous analysis

The previous code (`submission/build_roles.py`) does not use the names Next or Goalkeeper. These are the roles it measured:

| In the code | Current definition | Equivalent role in this framework |
|---|---|---|
| Help (strong side / weak side) | Defender not assigned to the receiver who comes within 6 feet of him between the pass and the shot | No direct equivalent (Next? Goalkeeper?) |
| Last | The closest to the hoop at the moment of the shot, on the weak side and within 6 feet of his attacker | Functionally closer to **Goalkeeper** |
| Rebound advantage | Defenders minus attackers within 10 feet of the hoop | Phase 3 |
| Pick with pass (the point guard's first pass after the pick) | Includes the pass to the screener | Cut between Phase 1 and Phase 2. **Differs:** in this framework, the pass to the screener stays in Phase 1 |
| Over / under, recovery | Only as variables or in earlier explorations (not included) | Ball defender and screener defender |

**Decided:** redo the analysis according to this framework (see section 5). This table stays as a reference for what the previous analysis measured.

## 5. Analysis according to the framework (first version)

Script: `framework_analysis/marco_pipeline.py`. It uses the SkillCorner events and the 25 fps tracking of the 10 games. Output: one row per pick with a show (`shows_roles_fases.csv`), with the assigned roles, the result of each phase and the fulfilment of each role's task in Phase 1.

### Implementation decisions

Details that the framework did not fix and that the code has resolved. All reviewed and confirmed.

1. **Side of the play (confirmed).** We take the side, across the width of the court, on which the screener is relative to the ball handler **1 second before the pick**. In the pick frame given by SkillCorner (the contact), the ball handler is a median of 2.6 feet from the screener's line, and tracking noise can flip the side. One second earlier, the median separation is 9 feet.
2. **Next "at passing distance" (confirmed).** No distance limit, but a defender whose attacker is in a **corner** cannot be Next. Corner: within about 14 feet of the baseline and more than 17 feet from the long axis of the court. With this rule, 214 of 608 picks are left without Next.
3. **Getting past the defender (confirmed).** Measured with the drives that SkillCorner marks as `blowby`.
4. **Phase 1, case A (confirmed).** A turnover or a missed pass inside the 2v2 counts as a defensive success. The 2v2 also "dies" if a new pick starts in the possession.
5. **Phase 2, corner (confirmed).** Either corner counts, not only the one on the side of the play: if the ball reaches a corner and has no continuation, Phase 2 ends.
6. **Paint touch (confirmed).** A touch by the offence that goes through the area (`key` or `ra`), or a pass received inside it.
7. **Phase 3 (confirmed).** The first shot after the pick is evaluated, if it comes before another pick. Shots with a foul are left out.
8. **Coordinates.** SkillCorner events are normalised: the offence always goes towards negative x and the y axis is inverted with respect to the tracking. The hoop is taken from the tracking.

### First results

| | Picks or shots | Defensive success |
|---|---|---|
| Picks with a show | 615 (608 with roles assigned, 214 without Next) | — |
| Phase 1 | 608 | 45 % |
| Phase 2 (only if there is a pass out of the 2v2) | 311 | 66 % |
| Phase 3 (first shot, no foul) | 340 | 36 % |

**Phase 1, breakdown.** Of the 608 picks, 164 end in a shot inside the 2v2 and 114 in a shot by the receiver of the pass out. These are the two main routes by which the offence wins.

**Phase 3.** The 36 % counts baskets as a failure, so it mixes the rebound with shooting accuracy. To assess the collective positioning (rebound advantage) only missed shots must be considered.

### Tasks by role in Phase 1 (first measurement)

Confirmed decisions:
- **Screen line:** the position of the screener at the moment of the pick. The court is split with a vertical line through that point. The ball handler is followed while he has the ball, up to his first pass. The screener defender fails if the ball handler crosses the line **and also** advances towards the hoop (gets more than 1 foot closer than where he was at the pick) or makes the direct pass to the screener (completed pass, clean or not).
- **Clean pass to the screener:** the pass is completed and the screener receives with no defender within 4 feet, because nobody arrived in time.
- **Next's corner:** only the one on the side of the play. If the ball handler goes to the right, the right corner counts.
- **Pass behind (Last):** completed pass to an attacker inside the paint who is not the screener.
- **Goalkeeper:** the screener receives in the paint with no defender within 4 feet.

| Role | Picks measured | Task fails | F1 success if fulfilled | F1 success if failed |
|---|---|---|---|---|
| Screener defender | 608 | 402 (66 %) | 50 % | 43 % |
| Ball defender | 608 | 121 (20 %) | 49 % | 30 % |
| Next | 394 (with Next) | 32 (8 %) | 50 % | 6 % |
| Last | 608 | 10 (2 %) | 46 % | 20 % |
| Goalkeeper | 608 | 29 (5 %) | 47 % | 17 % |

Provisional reading (descriptive, no statistical tests yet):
- **Next** is the role that separates most: when he fails, the defence wins Phase 1 in only 6 % of cases, against 50 % when he fulfils.
- **Ball defender:** when he fails, success drops from 49 % to 30 %.
- **Last and Goalkeeper** fail very few times (10 and 29 cases). The difference is large, but the sample is not enough to conclude anything.
- **Screener defender.** Crossing the line, on its own, did not separate: it happened in 79 % of picks and did not change the result (46 % against 44 %). With the added condition (advances towards the hoop or can make the direct pass to the screener), he fails in 66 % and it now separates: 50 % Phase 1 success if he fulfils against 43 % if he fails. Only among the picks in which the ball handler crosses the line, the difference is larger: 59 % if he neither advances nor passes to the screener, against 43 % if he does.

### Tasks by role in Phase 2 (first measurement)

Measured between the pass out of the 2v2 and the end of Phase 2. Roles are those assigned at the pick.

| Role | Fails if… |
|---|---|
| Screener defender | The screener receives with no defender within 4 feet; or 1.5 s after the pass out his defender is still more than 6 feet from him; or there is a pass to the drop **after** he has recovered. |
| Next | His attacker touches the paint dribbling: a touch of his that starts outside the area, with dribbles, and enters it. |
| Last | There is a pass to the drop **before** the screener defender recovers, or his attacker receives in the opposite corner and gets past him. |
| Goalkeeper | The player who receives in the corner gets past him or shoots without opposition (`contested = false`). Only applies if the ball reaches the corner. |

**The drop** (inside triangulation: pass from outside to a player inside the paint) is a shared responsibility of the **Last** and the **screener defender**. The Last keeps the role he had at the pick and has to hold that space until the screener defender arrives. The screener defender is considered to have arrived if he is within 6 feet of the screener at the moment of the pass. If the pass to the drop arrives earlier, the Last fails; if it arrives later, the screener defender fails.

| Role | Picks measured | Task fails | F2 success if fulfilled | F2 success if failed |
|---|---|---|---|---|
| Screener defender | 311 | 118 (38 %) | 72 % | 57 % |
| Next | 203 (with Next) | 13 (6 %) | 74 % | 0 % |
| Last | 311 | 9 (3 %) | 68 % | 0 % |
| Goalkeeper | 76 (ball in the corner) | 14 (18 %) | 68 % | 57 % |

Provisional reading:
- **The drop:** there are 17 passes to the drop. In 8 the pass arrives before the screener defender recovers (the Last fails) and in 9 after (the screener defender fails).
- **Screener defender:** failing lowers Phase 2 success from 72 % to 57 %.
- **Goalkeeper:** with 76 applicable cases, failing lowers success from 68 % to 57 %.
- **Next.** With `blowby` he never failed: SkillCorner marks it in only 10 of 311 Phase 2 plays. It was changed to "his attacker touches the paint dribbling": he fails in 13 cases and the defence loses Phase 2 in all of them. As with the Last, it is circular, because that touch is already the failure of the phase.
- **Circularity.** The Next and Last tasks in Phase 2 include a paint touch, so their relationship with phase success is automatic. To assess these roles in Phase 2, **how many times they fail** and **what share of the paint touches each one explains** is more useful than the difference in success.
- **Last in Phase 2 (decided):** he keeps the role assigned at the pick, even if the ball changes sides.

**Which role fails on each paint touch.** There are 105 plays with a paint touch in Phase 2 (defensive failure). A play can have more than one role that fails:

| Role | Paint touches in which he fails |
|---|---|
| Screener defender | 51 (49 %) |
| Next | 13 (12 %) |
| Last | 9 (9 %) |
| Goalkeeper | 6 (6 %) |
| No role fails | 39 (37 %) |

In 39 of the 105 paint touches no role fails according to these rules. Those touches come from actions that the framework does not yet assign to anyone: for example, the drive of an attacker who is not the Next's, or a pass to the paint from inside.

### Origin of the paint touches with no responsible role

Script: `framework_analysis/origen_toques_pintura.py`. The first paint touch of each of the 39 plays is analysed.

| Who touches the paint | Enters dribbling | Enters without dribbling | Receives inside | Total |
|---|---|---|---|---|
| Goalkeeper's attacker | 11 | 2 | 3 | 16 |
| Last's attacker | 10 | 1 | 0 | 11 |
| Ball handler | 5 | 0 | 0 | 5 |
| Attacker with no role | 5 | 0 | 0 | 5 |
| Next's attacker | 0 | 2 | 0 | 2 |
| **Total** | **31** | **5** | **3** | **39** |

Reading:
- **31 of the 39 are dribble drives.** They are made mostly by the Goalkeeper's (11) and the Last's (10) attackers. In Phase 2, the framework only asks these two roles for the 1v1 in a corner, so a drive from the wing or the centre is attributed to nobody.
- **The ball handler drives again in 5.** The ball defender has no task in Phase 2.
- **19 of the 39 plays are "without Next".** In them, the defender who would be closest to the ball has no role (or is Last or Goalkeeper without that task), and his attacker can drive without anyone failing.
- **Decided:** all defenders have in Phase 2 the task of **holding the 1v1**: whoever lets his attacker touch the paint dribbling fails. It is also added to the ball defender and the defender with no role.

**With the 1v1 for everyone** (105 paint touches; a play can have several roles that fail):

| Role | Failures in Phase 2 | Paint touches in which he fails | F2 success if fulfilled | F2 success if failed |
|---|---|---|---|---|
| Screener defender | 118 of 311 | 51 | 72 % | 57 % |
| Ball defender | 10 of 311 | 10 | 68 % | 0 % |
| Next | 13 of 203 | 13 | 74 % | 0 % |
| Last | 29 of 311 | 29 | 73 % | 0 % |
| Goalkeeper | 30 of 311 | 22 | 70 % | 27 % |
| No role | 8 of 108 | 8 | 66 % | 0 % |
| No role fails | — | 8 | — | — |

**The 8 remaining touches, one by one:**
- **2 are drives by the Next's attacker** that SkillCorner records as a drive but with 0 dribbles in the touch. It is an inconsistency in the data: they should count as a Next failure in the 1v1.
- **6 are receptions without a dribble that end in the paint.** The attacker (the Goalkeeper's in 5, the Last's in 1) receives near the area (short corner, mid post) or inside, and enters or finishes without dribbling. In 4 of them the pass comes from the ball handler **from inside the paint**, that is, the ball handler had already driven in the 2v2. These passes do not count as a drop because the rule only considers passes from outside the area.

**Adjustments decided:**
1. A drive recorded by SkillCorner counts as a lost 1v1 even if the touch has 0 dribbles.
2. If the ball handler passes **from inside the paint** and the receiver touches the area, the responsible is the ball defender or the screener defender, because the ball handler was allowed to reach the paint. It is decided with Phase 1: if the screener defender failed there, it is assigned to him; if the ball defender failed, to him; if both failed or neither, to both.

3. **Help provoked by the ball handler.** If in Phase 1 the ball handler beat the screener defender and a pass of his ends in a paint touch, the failure is the screener defender's: his mistake forced another defender to help (for example, the Goalkeeper sinks to the drop and his attacker receives alone).
4. **Reception in the paint** (pass behind of the Last, drop, screener's reception for the Goalkeeper): decided by **where the receiver's touch starts**, not by the region of the pass event. Reason: SkillCorner sometimes places in the "short corner" a baseline cut that, according to the tracking, is received 4 feet from the hoop.

**Final attribution of the 105 Phase 2 paint touches:**

| Role | Failures in Phase 2 | Paint touches in which he fails | F2 success if fulfilled | F2 success if failed |
|---|---|---|---|---|
| Screener defender | 138 of 311 | 71 | 80 % | 49 % |
| Ball defender | 12 of 311 | 12 | 69 % | 0 % |
| Next | 15 of 203 | 15 | 74 % | 0 % |
| Last | 32 of 311 | 32 | 74 % | 0 % |
| Goalkeeper | 30 of 311 | 22 | 70 % | 27 % |
| No role | 8 of 108 | 8 | 66 % | 0 % |
| No role fails | — | 0 | — | — |

All Phase 2 paint touches now have at least one responsible role. A play can have several.

**With adjustments 3 and 4 Phase 1 also changes:** the Last goes from 9 to 10 failures (the baseline cut) and the Goalkeeper from 16 to 29 (receptions by the screener in the paint that the region of the pass placed outside).

## 6. Statistical tests

Script: `framework_analysis/estadistica.py`.

**Method.** For each task, a linear probability model: phase success according to whether the role fails the task (0/1). The coefficient is the difference in success between failing and fulfilling, in percentage points (pp). Errors are clustered by game, with a t distribution with 9 degrees of freedom because there are 10 games. The 95 % confidence intervals come from resampling games (2,000 repetitions). Then, a joint model with all the tasks at once.

**Circular tasks.** If the failure of a task is by definition the failure of the phase, the test is not informative. They are flagged and, when possible, the non-circular part is tested separately.
- **Phase 1:** the full Next is circular, because it includes his attacker receiving and shooting, which is already a failure of the phase. The direct pass to the corner is tested separately.
- **Phase 2:** the ball defender, the Next, the Last, the defender with no role, the full screener defender and the full Goalkeeper are circular, because their failures include paint touches. The screener defender's recovery and the Goalkeeper's 1v1 in the corner are tested separately.

### Phase 1 (608 picks, mean success 45 %)

| Task | Failures | Success if fulfilled → if failed | Difference [95 % CI] | p |
|---|---|---|---|---|
| Screener defender | 402 | 50 % → 43 % | −6.5 pp [−14.6; +2.2] | 0.19 |
| **Ball defender** | 121 | 49 % → 30 % | **−19.3 pp [−26.3; −13.4]** | **< 0.001** |
| Next: direct pass to the corner | 9 | 47 % → 22 % | −24.5 pp [−46.5; +0.6] | 0.07 |
| Last | 10 | 46 % → 20 % | −25.7 pp [−46.8; −0.9] | 0.08 |
| **Goalkeeper** | 29 | 47 % → 17 % | **−29.4 pp [−41.0; −16.8]** | **0.001** |
| *Full Next (circular)* | 32 | 50 % → 6 % | −43.5 pp | — |

**Joint model** (608 picks; without the Next, which only exists in 394):

| Task | Difference [95 % CI] | p |
|---|---|---|
| Screener defender | −5.1 pp [−13.2; +3.6] | 0.31 |
| **Ball defender** | **−14.2 pp [−22.5; −6.7]** | **0.006** |
| Last | −23.9 pp [−46.0; +2.8] | 0.10 |
| Goalkeeper | −17.2 pp [−30.5; −0.6] | 0.05 |

### Phase 2 (311 picks with a pass out, mean success 66 %)

| Task | Failures | Success if fulfilled → if failed | Difference [95 % CI] | p |
|---|---|---|---|---|
| Screener defender: recovery | 112 | 70 % → 60 % | −10.0 pp [−18.4; +0.2] | 0.07 |
| Goalkeeper: 1v1 in the corner | 14 of 76 | 68 % → 57 % | −10.6 pp [−38.6; +17.9] | 0.47 |

The other Phase 2 tasks are circular: their failure implies a paint touch and, therefore, the failure of the phase. For those roles, the useful measure is the attribution in section 5: in how many paint touches each one fails.

### Reading

- **Phase 1, ball defender.** It is the most solid result. When he allows a clean pass to the screener or gets beaten, the defence wins Phase 1 about 14–19 points less. It holds in the joint model.
- **Phase 1, Goalkeeper.** When the screener receives alone in the paint, success drops about 17–29 points. It is significant on its own and borderline in the joint model.
- **Phase 1, Last and Next in the corner.** The differences are large, but with 9 or 10 failures the intervals are very wide. They go in the expected direction, without significance.
- **Phase 1, screener defender.** He fails in two out of three picks, but the effect is small and not significant.
- **Phase 2, screener defender's recovery.** Not recovering in time lowers success by about 10 points (p = 0.07), borderline significance. In the attribution, the screener defender is also the most frequent responsible for paint touches (71 of 105).

**Limitations.** There are 10 games, and with so few groups the clustered errors are imprecise; that is why intervals by resampling games are also given. They are associations, not causes. Many rules were adjusted after seeing the data (see sections 5 and 6), so the p-values must be read as exploratory.

## 7. Phase 2 in depth (without circularity)

Script: `framework_analysis/fase2_profundo.py`. The Phase 2 tasks are defined by the paint touch, which is also the failure of the phase. To get out of that circularity the phase is examined in two ways.

### 7.1 Consequences: does touching the paint cost points?

Points of the action = first shot after the pick (if it comes before another pick) plus the made free throws of the possession from the start of Phase 2.

| | Without paint touch (206) | With paint touch (105) | Difference [95 % CI] | p |
|---|---|---|---|---|
| Points per action | 0.72 | 0.94 | +0.22 [0.00; +0.42] | 0.08 |
| Actions with a shot | 59 % | 68 % | +9 pp [−2; +19] | 0.14 |
| Expected points of the shot (SkillCorner quality) | 0.59 | 0.67 | +0.08 [−0.04; +0.24] | 0.31 |
| **Actions with a foul** | **4 %** | **14 %** | **+10 pp [+5; +16]** | **0.008** |

**Reading.** The objective of the phase is well chosen, but its cost does not come from better shots, it comes from **fouls**. Touching the paint triples fouls (from 4 % to 14 %) and that explains most of the +0.22 points per action. Shot quality barely changes.

**By role** (points per action, failure versus fulfilment): with 8–32 failures per role, no difference is reliable except for the defender with no role, with only 8 cases. The Next's failure is the one most associated with fouls: 27 % against 7 % (p = 0.09).

### 7.2 Situation at the start of Phase 2: can the paint touch be seen coming?

Position of each defender at the moment of the pass out of the 2v2, before anything happens. Medians in feet, and effect of being 5 feet further away on the probability of a paint touch.

| Measure | Without touch | With touch | Effect of +5 feet | p |
|---|---|---|---|---|
| Screener defender → screener | 6.5 | 6.9 | −0.4 pp | 0.90 |
| Ball defender → ball handler | 5.2 | 5.3 | +2.0 pp | 0.41 |
| Next → his attacker | 9.8 | 9.5 | −0.6 pp | 0.84 |
| Goalkeeper → his attacker | 12.6 | 10.5 | −3.8 pp | 0.13 |
| Goalkeeper → hoop | 10.1 | 11.2 | +3.2 pp | 0.36 |
| Last → hoop | 15.8 | 14.8 | −2.8 pp | 0.43 |
| Defender closest to the hoop → hoop | 8.3 | 8.6 | +1.7 pp | 0.70 |

**Reading.** The positioning at the moment of the pass out **does not anticipate** the paint touch. No measure comes close to significance. What decides Phase 2 is what happens **after** the pass: the reaction (recovering, closing out, holding the 1v1). It is consistent with the attribution in section 5, where the screener defender, who has to recover, is the most frequent responsible.

### 7.3 Conclusion on Phase 2

- Touching the paint does cost: mostly in fouls and free throws, less in shot quality.
- The touch does not depend on how the defence is positioned when the ball leaves, but on how it reacts.
- The key role is the **screener defender**: he appears in 71 of the 105 paint touches, and not recovering in time lowers phase success by about 10 points (p = 0.07).
- With 10 games, the differences by role in points are not reliable. They are trends.

## 8. Thesis: the snowball

Basketball is a chained game: one advantage leads to another. In the show, the chain would be:

> the show breaks → another defender has to help → the receiver's defender arrives late → paint touch, foul or open shot → points

Script: `framework_analysis/cadena.py`. These are the 311 plays with a pass out of the 2v2. Each link is tested separately (linear probability, errors clustered by game, CI by resampling games).

**Measures of each link:**
- **Broken show:** in Phase 1 the ball defender or the screener defender fails.
- **Forced help:** an off-ball defender (Next, Goalkeeper, Last, no role) gets within 6 feet of the ball handler or the screener between the pick and the pass out.
- **Distance at reception:** distance of the closest defender to the receiver of the pass out when he receives. Median: 9 feet.

### Links

| Link | Effect [95 % CI] | p |
|---|---|---|
| **Broken show → forced help** | **+20 pp [+5; +35]** | **0.03** |
| Forced help → distance at reception | +0.6 feet [+0.1; +1.4] | 0.16 |
| Broken show → distance at reception | +0.4 feet [−0.1; +0.9] | 0.19 |
| **+5 feet at reception → the receiver shoots** | **+15 pp [+11; +20]** | **< 0.001** |
| **+5 feet at reception → expected points of the shot** | **+0.21 [+0.16; +0.27]** | **< 0.001** |
| **+5 feet at reception → paint touch** | **−16 pp [−20; −10]** | **< 0.001** |
| Paint touch → points | +0.22 [−0.02; +0.43] | 0.08 |
| **Foul → points** | **+0.63 [+0.25; +0.90]** | **0.006** |
| **Each additional advantage of the offence → points** | **+0.18 [+0.05; +0.34]** | **0.04** |

### By distance band at reception

| Distance | Plays | The receiver shoots | Paint touch | Expected points of the shot | Points |
|---|---|---|---|---|---|
| < 4 feet | 16 | 31 % | 62 % | 0.48 | 0.62 |
| 4–7 feet | 58 | 28 % | 47 % | 0.53 | 0.98 |
| 7–10 feet | 126 | 31 % | 34 % | 0.51 | 0.56 |
| 10–15 feet | 94 | 45 % | 26 % | 0.79 | 0.97 |
| > 15 feet | 17 | 71 % | 6 % | 0.89 | 1.12 |

### Reading

1. **The chain exists, but it forks.** Breaking the show forces help (+20 pp). From the reception on, the offence has two exits:
   - **Defender far away → open shot.** For every 5 extra feet, the receiver shoots 15 pp more and with a better shot (+0.21 expected points).
   - **Defender on top of him → the ball keeps moving and ends in the paint.** With the defender within 4 feet, there is a paint touch in 62 % of plays.
2. **Advantages add up.** Each link the offence wins adds about 0.18 points per action (p = 0.04).
3. **The weakest link is "help → arriving late".** Help lengthens the distance at reception, but little (+0.6 feet, not significant). The "closest defender" measure may not capture well who had to close out.
4. **Consequence for the framework.** The Phase 2 objective ("deny the paint touch") only covers one of the two exits. An open shot after a late arrival currently counts as a **success** of Phase 2, even if it is the offence's best shot. **[OPEN]** Decide whether the Phase 2 objective becomes "deny the paint touch **or the open shot**", or whether the phase is measured by expected points.


## 9. Frozen rules and current results

Version 2 (16-12-2026): incorporates the well-defended shot (`plus` or `blocked`) as a success in Phase 1, the PoA, the "used" advantages and the separation between advantage and outcome. The version 1 figures are in sections 5 to 8. Everything below comes from `framework_analysis/marco_pipeline.py` (roles, phases, tasks and first responsible), `estadistica.py`, `fase2_profundo.py` and `cadena.py`.

### 9.1 Scope and data

- Direct picks with a **show** (`scrDefType = show`) in the 10 SkillCorner games: 615 picks, 608 with roles assigned.
- SkillCorner events and tracking at 25 fps. The events are normalised (attack towards negative x and inverted y axis); the hoop is taken from the tracking.

### 9.2 Roles

At the moment of the pick, among the three defenders who defend neither the ball handler nor the screener:

1. **Side of the play:** the side, across the width of the court, on which the screener is relative to the ball handler **1 second before the pick**.
2. **Next:** the defender on the side of the play whose attacker is closest to the ball handler. The defender of an attacker who is in a corner (within about 14 feet of the baseline and more than 17 feet from the long axis) cannot be Next. If there is none, the play is **without Next**.
3. **Goalkeeper:** of the rest, the one closest to the line between the screener and the hoop.
4. **Last:** the one left. Without Next, of the two remaining the one closest to the hoop; the other is left with **no role**.
5. **Ties** (less than 1 foot difference): the one closest to the hoop wins.
6. Roles are kept for the whole action. In Phase 2, Goalkeeper and Last swap functions: the Goalkeeper goes out to the corner and the Last collects the drop.

### 9.3 Phases and their defensive success

- **Phase 1 (2v2):** from the pick to the first pass out of the 2v2. The defence wins if the 2v2 dies without a pass out or a shot (including turnovers, missed passes and a new pick), or if the receiver of the pass out, in his first action, does not shoot, does not get past, does not pass to the corner on the side of the play and does not triangulate with the screener. **A well-defended shot counts as a defensive success**, whether it is taken by the ball handler, the screener or the receiver of the pass out. Well defended = SkillCorner contest level `plus` or `blocked` (0.81 and 0 points per shot). An `average` shot is still a failure: it leaves 1.03 points per shot, at the level of the average shot.
- **Phase 2 (ball out of the 2v2):** from the pass out until the advantage dies (the ball goes back to the ball handler, reaches a corner without continuation, shot, turnover or new pick). **The defence wins if there is no paint touch and no open shot.** Open shot = without opposition (`open` or `light`) or an `average` three, which is worth the same as a `light` (1.08 against 1.09 expected points per shot).
- **Phase 3 (shot):** first shot after the pick, no foul. The defence wins with a defensive rebound or an inbound in its favour.

### 9.4 Tasks: when each role fails

**Phase 1**

| Role | Fails if… |
|---|---|
| Screener defender | The ball handler crosses the vertical line of the screen towards the screen side **and** SkillCorner records a drive of his from the screen (`drive` with `category = pick`), or he makes the direct pass to the screener, **and the advantage is used**: the ball handler shoots or forces a defender from outside the 2v2 to help (within 6 feet of the ball handler in the next 2 s). The pass to the screener is no longer enough, because it has its own failure (ball defender). |
| Ball defender | Clean pass to the screener (he receives with no defender within 4 feet) **that is used**: the screener shoots, receives alone in the paint, they triangulate, or a defender from outside the 2v2 comes out to him in the next 2 s. |
| Next | Direct pass to the corner on the side of the play without going through his attacker, or his attacker receives the pass out and shoots or gets past. |
| Last | Pass behind: an attacker who is not the screener receives inside the paint. |
| Goalkeeper | The screener receives alone inside the paint. |

**Phase 2**

| Role | Fails if… |
|---|---|
| All | **Holding the 1v1:** his attacker touches the paint dribbling (or with a recorded drive even if the touch has 0 dribbles). **Open shot:** his attacker shoots without opposition. |
| Screener defender | The screener receives alone; **he arrives late and it is used** (see the graded recovery, below); pass to the drop after he has recovered; or the ball handler, who beat him in Phase 1, makes a pass that ends in a paint touch. |
| Ball defender | The ball handler assists from inside the paint and in Phase 1 he was the one beaten (if both defenders or neither were beaten, both are to blame). |
| Last | Pass to the drop before the screener defender recovers, or his attacker receives in the opposite corner and gets past him. |
| Goalkeeper | The player who receives in the corner gets past him or shoots without opposition. |

"Receiving inside the paint" is decided by where the receiver's touch starts, not by the region of the pass event.

**Screener defender's recovery, by degrees.** Arriving late is only a failure if the offence punishes it. If he arrives late and nothing happens, that stretch is won by the defence.

| State | Rule |
|---|---|
| On time | At 1.5 s after the pass out he is 6 feet or less from the screener. |
| Late, no cost | At 1.5 s he is more than 6 feet away, but the offence does not use it. |
| Late and used (failure) | At 1.5 s he is more than 6 feet away and, while still far, the screener receives alone, the Last has to come out to the drop, or the paint touch or open shot arrives. |
| Short Phase 2, used (failure) | Phase 2 lasts less than 1.5 s and, at the moment of the outcome (touch or open shot), he is still more than 6 feet away. |
| Short Phase 2, neutral | Phase 2 lasts less than 1.5 s and none of the above holds: there was no time to recover and he is not blamed. |

**Advantage versus outcome.** The failures that are the outcome itself (the Phase 1 closings, losing the 1v1 with a paint touch and the Phase 2 open shot) are used to attribute who concedes it, but **do not count as an offensive advantage**. The advantages are the intermediate failures. "He gets beaten" (`blowby` of the ball defender) is recorded but does not count: in this sample it almost never ends in anything (11 of 12 actions without points). Advantages: winning the line, clean pass, the screener receives alone, pass behind, direct pass to the corner, receiving and attacking (Next), arriving late and it being used, pass to the drop and the ball handler's assists from the paint.

### 9.5 First responsible

In each action that ends in a failure (the defence loses Phase 1 or Phase 2), the responsible is **the role of the first failure of the whole action**. If no role has failed earlier, the way Phase 1 closes decides the responsibility:

| Phase 1 closing | Responsible |
|---|---|
| The ball handler shoots inside the 2v2 (they break the screen) | Screener defender |
| The screener shoots on the continuation | Goalkeeper |
| The receiver of the pass out shoots, pass towards the side of the play | Next (if there is no Next, the receiver's defender) |
| The receiver of the pass out shoots, pass behind | Last |
| They triangulate with the screener | Screener defender |
| Pass to the corner without Next | Defender of the corner player |

These closings only count for the first responsible. They do not enter each role's failure rate, because they are the failure of the phase itself.

### 9.6 Current results

The full detail (tables, intervals, procedure and decision history) is in the `documentation/` folder, above all in `documentation/09_resultados.md`. Here, the essentials.

- **Success by phase:** Phase 1, 67 % (608 picks). Phase 2, 44 % (311; paint touch 105, open shot 89). **281 of 608 actions (46 %) end in a failure.**
- **First responsible:** screener defender 38 %, ball defender 20 %, Last 14 %, Goalkeeper 13 %, Next 10 %, no role 4 %, none 2 %.
- **Phase 1 tasks:** clean pass used (ball defender) −16.8 pp of success (p = 0.004); Goalkeeper −16.2 pp (p = 0.047); the line used has no effect.
- **PoA** (expected points each advantage adds; ridge, λ = 10): Next, his attacker receives and attacks +0.31 [+0.04; +0.62]; clean pass to the screener +0.28 [+0.15; +0.41]; the ball handler assists from the paint +0.25 [+0.01; +0.55]; screener alone in the paint (Goalkeeper) +0.24 [+0.04; +0.49]. Winning the line +0.06 and not recovering in time +0.12, with no clear interval. The PoA is the same with the three well-defended shot criteria tested.
- **Advantages per action** (mean 0.55): with 0, the defence wins 65 %; with 1, 39 %; with 2, 32 %; with 3 or more, 8 %.
- **Phase 2:** losing it costs +0.64 points per action (p = 0.001); the open shot, +0.72 (p = 0.002). A Next sunk deeper towards the hoop at the start of Phase 2 is associated with more failure (−7.0 pp per 5 feet, p = 0.011).
- **Snowball:** broken show → forced help +43 pp (p < 0.001); +5 feet at reception → open shot +20 pp and touch −16 pp; each additional link → +0.26 points (p = 0.008).
- **Graded recovery:** late with no cost, the defence loses Phase 2 27 %; late and used, 83 %.
- **Rebound (Phase 3, section 2):** show DRB% 69.4 % against 74.1 % for the rest (−4.7 pp [−14.1; +4.6]). Standardised by pick type, −4.3 pp [−14.3; +5.3]. There is no evidence that the show rebounds worse; the difference is concentrated in threes.

### 9.7 Check of the SkillCorner labels against the tracking

See `documentation/08_etiquetas_skillcorner.md`. `contestLevel` is reproduced 73 % of the time with the defender's distance and position (AUC 0.80); `blowby` coincides with ending ahead of the defender in 85 % of cases; `shotQuality` is calibrated against real accuracy. The `average` level mixes well-defended 2-pointers (0.83 expected points) and threes that are worth the same as a `light` (1.08).

### 9.8 Conclusions

1. **The show is lost through the pass to the screener, not through the line.**
2. **Help failures are rare but cost** as much as or more than the clean pass.
3. **Losing Phase 2 is expensive, mostly because of the open shot.**
4. **Advantages chain together** like a snowball.
5. **The chain forks at the reception:** defender far away, open shot; on top of him, paint touch and fouls.
6. **Arriving late is not a failure if nobody punishes it.**

**Limitations.** 10 games; associations, not causes; rules fixed partly after seeing the data (exploratory p-values); Phase 2 tasks and graded recovery are circular; partial dependence on SkillCorner labels; the PoA prices, it does not predict.
