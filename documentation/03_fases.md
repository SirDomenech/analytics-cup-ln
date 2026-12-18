# 3. Phases

Each action is split into three phases, each with its own defensive objective:

| Phase | From → to | Defence's objective |
|---|---|---|
| **1. Pick (2v2)** | The pick → the first pass out of the 2v2 or the end of the 2v2 | Deny circulation and delay the finish |
| **2. Ball out** | The first pass out → the advantage dies | Deny the paint touch and the open shot |
| **3. Shot** | The shot → the change of possession | Change of possession without a basket (rebound). **Not analysed in this version.** |

## 3.1 Phase 1 (`fase1`)

The timeline is walked from the pick frame. The first of these situations decides the phase:

| Situation | Result | Recorded reason |
|---|---|---|
| New pick | Defence wins | `A: 2c2 muere (nueva acción)` (2v2 dies, new action) |
| **Well-defended** shot by the ball handler or the screener | Defence wins | `A: tiro contestado en 2c2` (contested shot in the 2v2) |
| Shot by the ball handler or the screener that is not well defended | Defence loses | `finaliza en 2c2` (finishes in the 2v2) |
| Turnover | Defence wins | `A: pérdida` (turnover) |
| Incomplete pass by the ball handler or the screener | Defence wins | `A: pase fallado` (missed pass) |
| Pass between ball handler and screener | Phase continues | — |
| **Pass out of the 2v2** | The receiver's first action is evaluated (below) | — |
| Possession ends | Defence wins | `A: fin de posesión` (end of possession) |

**First action of the receiver of the pass out** (`primera_accion`: his first shot, pass, turnover or drive with `blowby`):

| First action | Result | Reason |
|---|---|---|
| Well-defended shot | Defence wins | `B: receptor tira contestado` (receiver shoots contested) |
| Shot not well defended | Loses | `B: receptor tira` (receiver shoots) |
| Drive in which he gets past | Loses | `B: receptor rebasa` (receiver gets past) |
| Pass to the screener (triangulation) | Loses | `B: triangula con el bloqueador` (triangulates with the screener) |
| Pass to the corner on the side of the play | Loses | `B: pase a la esquina del lado` (pass to the corner on the side) |
| Pass back to the ball handler | Wins | `B: vuelve al manejador` (back to the ball handler) |
| Pass to another player | Wins Phase 1; Phase 2 starts | `B: pase a otro (Fase 2)` (pass to another, Phase 2) |
| None of the above | Wins | `B: receptor sin acción` (receiver without action) |

**Well-defended shot.** SkillCorner contest level `plus` or `blocked`. An `average` counts as not well defended. See [08_etiquetas_skillcorner.md](08_etiquetas_skillcorner.md) and the robustness check in [07_poa.md](07_poa.md).

## 3.2 Phase 2 (`fase2`)

It starts at the first pass out of the 2v2 (its `startFrame`). It ends at the first of these moments:

| End | Reason |
|---|---|
| Shot or turnover | `tiro` / `pérdida` (shot / turnover) |
| New pick | `nueva acción` (new action) |
| The ball goes back to the ball handler | `vuelve al manejador` (back to the ball handler) |
| Pass to a corner whose receiver has no continuation (does not shoot, drive or pass to the paint) | `esquina sin continuación` (corner without continuation) |
| Possession ends | `fin de posesión` (end of possession) |

**The defence wins Phase 2 if there is no paint touch and no open shot.**

- **Paint touch:** some touch of the possession inside the phase goes through `key` or `ra`, or some completed pass is received in the paint.
- **Open shot** (`es_liberado`): shot without opposition (`open` or `light`, that is `contested = false`) **or a three-pointer with `average` level**. The `average` three is included because it is worth the same as a `light` one: 1.08 against 1.09 expected points per shot.

## 3.3 Phase 3 (`fase3`)

First shot after the pick, before another pick. Basket: the defence loses. Foul on the shot: not assessed. If missed: defensive rebound or defensive inbound, the defence wins; offensive rebound, it loses. The "rebound advantage" is recorded (defenders minus attackers within 10 feet of the hoop at the shot), but **Phase 3 is not part of the results of this version**.

## 3.4 Action with a failure

An action ends in a defensive failure if the defence loses Phase 1 or Phase 2 (`fracaso_accion`).
