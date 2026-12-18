# 5. Attribution and outcomes

## 5.1 Advantage versus outcome

At the beginning we counted as "offensive advantage" everything that happened in the action, including the shot itself or the paint touch. That made the analysis circular: a lost action always had at least one advantage, because the defeat itself was counted as an advantage.

They are now separated (`es_desenlace` in `marco_pipeline.py`). The following are **outcomes**:
- all the closings of Phase 1 (`cierre F1: …`);
- in Phase 2, losing the 1v1 with a paint touch, the open shot and being beaten in the corner.

Outcomes are stored in `secuencia` for attribution, but they do not count in `n_ventajas` or in the PoA.

## 5.2 Phase 1 closings

When Phase 1 is lost, the closing says who concedes the outcome:

| Phase 1 closing | Responsible |
|---|---|
| The ball handler shoots inside the 2v2 (they break the screen) | Screener defender |
| The screener shoots on the continuation | Goalkeeper |
| The receiver of the pass out shoots, pass towards the side of the play | Next (without Next, the receiver's defender) |
| The receiver of the pass out shoots, pass behind | Last |
| They triangulate with the screener | Screener defender |
| Pass to the corner without Next | Defender of the player who receives in the corner |

The side of the pass is decided with the `−y` of `receiverLoc` relative to the side of the play.

## 5.3 First responsible

In each action with a failure, the responsible is **the role of the first failure of the whole action** (Phase 1 and Phase 2), sorting all the events in `secuencia` by frame, outcomes included.

- If nobody failed earlier, the Phase 1 closing (or the Phase 2 outcome) decides.
- If there is no event at all, the responsible is `ninguno` (none).
- Columns: `primer_responsable`, `primer_motivo`, `primer_frame`, `n_fallos`.

Reason for this rule: one failure chains others (snowball). Blaming everyone who fails adds noise; the first one to concede the advantage is the one who opens the chain.

## 5.4 Diagrams

- `flujo_ventajas.html` (Sankey): who fails first → how he fails → how the defence loses. Only actions with a failure.
- `red_ventajas.html` (network): each dot is a type of advantage (phase, role, type); the edges join consecutive advantages of the same action, from the pick to the outcome. It includes the PoA of each advantage.
