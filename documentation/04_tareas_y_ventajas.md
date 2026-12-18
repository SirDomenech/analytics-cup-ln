# 4. Tasks and advantages

## 4.1 Concepts

- **Task:** what a role has to do in a phase.
- **Failure (or offensive advantage):** the task is not fulfilled and the offence takes advantage of it. Each failure is stored with its frame, the role and the reason, in the `secuencia` column.
- **Advantage used:** only what the offence punishes counts as an advantage. If a defender arrives late but nothing happens, that stretch is won by the defence.
- **Outcome:** the shot, the paint touch or the open shot that closes the action. It is recorded to know who concedes it, but it **does not count as an advantage** (see [05_atribucion_y_desenlaces.md](05_atribucion_y_desenlaces.md)).

## 4.2 Phase 1

| Role | Fails if… | Implementation |
|---|---|---|
| **Screener defender** | The ball handler crosses the vertical line of the screen towards the screen side **and** drives off the screen (`drive` with `category = pick`) or makes the direct pass to the screener, **and the advantage is used**: the ball handler shoots or forces a defender from outside the 2v2 to help (within 6 feet of the ball handler in the next 2 s). | `cruce_linea` with the tracking (ball handler's y position against the screener's at the start, in the direction of the side); `hay_ayuda` (`VENTANA_AYUDA = 50` frames, `AYUDA_D = 6`). Columns `t_bloq`, `linea_estado`, `linea_ayuda`. |
| **Ball defender** | **Clean pass to the screener** (he receives with no defender within 4 feet) **that is used**: the screener shoots, receives alone in the paint, they triangulate, or a defender from outside the 2v2 comes out to him in the next 2 s. | `espacio_recepcion` (receiver's touch: `location` against `closestDefLoc`), `ESPACIO = 4`. Columns `t_bal`, `pase_estado`, `pase_ayuda`. |
| **Next** | Direct pass to the corner on the side of the play without going through his attacker, or his attacker receives the pass out and shoots or gets past. | `esquina_del_lado` (corner region and the receiver's `−y` in the direction of the side). Columns `t_next`, `t_next_esquina`. |
| **Last** | Pass behind: an attacker who is not the screener receives inside the paint. | `recibe_en_pintura`. Column `t_last`. |
| **Goalkeeper** | The screener receives alone inside the paint. | Clean pass to the screener + `recibe_en_pintura`. Column `t_gk`. |

**"Receives in the paint"** is decided by where the receiver's touch starts (first region of `regionsIn`), not by the region of the pass event. Reason: a cut along the baseline that SkillCorner places in the short corner can end up being received inside.

**The ball defender is beaten** (`blowby` on a drive by the ball handler): it is recorded (`rebasan_bal`) but **is neither an advantage nor a failure**. In the sample, 11 of the 12 actions ended without points and their PoA came out negative; the check against the tracking confirms that the ball handler leaves his defender behind, but the advantage dies in the help (see [08_etiquetas_skillcorner.md](08_etiquetas_skillcorner.md)).

## 4.3 Phase 2

| Role | Fails if… |
|---|---|
| **All** | **Holding the 1v1:** his attacker touches the paint dribbling (a touch that starts outside the area, has dribbles and goes through it) or with a recorded drive even if the touch has 0 dribbles. **Open shot:** his attacker shoots open. |
| **Screener defender** | The screener receives alone (no defender within 4 feet); **he arrives late and it is used** (below); pass to the drop after he has recovered; or the ball handler, who beat him in Phase 1, makes a pass that ends in a paint touch. |
| **Ball defender** | The ball handler assists from inside the paint and in Phase 1 he was the one beaten. If in Phase 1 both defenders of the 2v2 were beaten, or neither, both are to blame. |
| **Last** | Pass to the drop before the screener defender recovers, or his attacker receives in the opposite corner and gets past him. |
| **Goalkeeper** | The player who receives in the corner drives or shoots open. Only applies if the ball reaches the corner. |

**Pass to the drop:** pass received in the paint from outside it. If in that frame the screener defender is already 6 feet or less from the screener, it is his fault; if not, it is the Last's, who had to hold that space until he arrived.

## 4.4 Screener defender's recovery, by degrees

At 1.5 s after the pass out (`RECUP_T = 37` frames) the distance between the screener defender and the screener is checked (`RECUP_D = 6` feet).

| State (`recup_estado`) | Rule | Failure? |
|---|---|---|
| `a_tiempo` (on time) | At 1.5 s he is 6 feet or less away. | No |
| `tarde_sin_coste` (late, no cost) | At 1.5 s he is more than 6 feet away, but the offence does not use it. | No |
| `tarde_aprovechada` (late, used) | At 1.5 s he is more than 6 feet away and, while still far, the screener receives alone, the Last has to come out to the drop, or the touch or open shot arrives. | Yes |
| `corta_aprovechada` (short, used) | Phase 2 lasts less than 1.5 s and, at the moment of the outcome, he is still more than 6 feet away. | Yes |
| `corta_neutra` (short, neutral) | Phase 2 lasts less than 1.5 s and none of the above holds. There was no time to recover. | No |

Other columns: `recup_seg` (seconds until he gets within 6 feet), `f2_seg` (duration of Phase 2), `recup_d_ini` and `recup_d_fin` (distances at the start and at the end).

## 4.5 List of advantages that count

Phase 1: the ball handler wins the line (used), clean pass to the screener (used), the screener receives alone in the paint, his attacker receives and attacks (Next), direct pass to the corner, pass behind.

Phase 2: the screener receives alone, no recovery in time (used), pass to the drop (Last or screener defender), the ball handler assists from the paint, help provoked by the ball handler.

`n_ventajas` counts the advantages of an action without counting the outcomes.
