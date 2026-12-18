# 2. Roles

## 2.1 Idea

In a pick with a show there are two defenders in the 2v2: the **ball defender** (of the ball handler) and the **screener defender**, who steps out to show. The other three defenders have a function depending on where they are:

| Role | Function in the framework |
|---|---|
| **Next** | Next defender to the ball, on the side of the play. Denies the pass on his side (extra pass, skip pass), holds his attacker in 1v1 and muddies the triangulation. |
| **Goalkeeper** | Collects the screener's drop at a considerable height. If the ball reaches the corner, he recovers. |
| **Last** | The goalkeeper of the opposite side: rotates over and denies the pass behind. |

Roles are assigned in the pick frame and **kept for the whole action**. In Phase 2, Goalkeeper and Last swap functions: the Goalkeeper goes out to the corner and the Last collects the drop.

## 2.2 Side of the play

It is the side the ball handler would go towards if he uses the screen: the side, across the width of the court, on which the screener is relative to the ball handler.

- It is measured **1 second before the pick** (25 frames), not in the pick frame.
- Reason: in the contact frame the ball handler is already almost on the screener's line and tracking noise can flip the side.
- Effect of this change: plays "without Next" went from 165 to 214. The side became better defined and some defenders stopped counting as being on the side of the play.

## 2.3 Algorithm (`asignar_roles` in `marco_pipeline.py`)

Candidates: the three matched defenders (according to the `matchups` in force in the pick frame) who are neither the ball defender nor the screener defender. If there are not exactly three with a tracking position, the pick is left out.

For each candidate we compute:
- distance to the hoop;
- whether he is on the side of the play (his y relative to the ball handler's, in the direction of the side);
- distance from **his attacker** to the ball handler;
- distance to the line between the screener and the hoop (the "drop line");
- whether his attacker is in a corner (tracking).

Assignment order:

1. **Next.** Among the defenders on the side of the play whose attacker is **not** in a corner, the one whose attacker is closest to the ball handler. If there is none, the play is **without Next**.
2. **Goalkeeper.** Of the rest, the one closest to the drop line (screener → hoop).
3. **Last.** Of the rest, the one closest to the hoop.
4. **No role.** If there was no Next, one defender is left without a role.

**Ties.** If two candidates are within 1 foot on the deciding criterion, the one closest to the hoop wins (`EMPATE = 1`, function `elegir`).

## 2.4 Design decisions (and why)

| Decision | Reason |
|---|---|
| Next always on the side of the play | He is the one on the ball handler's natural passing line when coming off the screen. |
| Defenders of attackers in the corner cannot be Next | Instead of setting a maximum distance, corners are excluded: the corner defender is not the "next" to the ball. |
| If there is no Next, it counts as "without Next" | Better than forcing a Next who does not meet the definition. |
| Last without Next = the closest to the hoop | The Last is the last man; without a Next, the other defender is left without a role. |
| Tie-break by closeness to the hoop | When in doubt, the one sunk deepest does the protecting job better. |

## 2.5 Result

608 picks with roles; 394 with Next and 214 without Next.
