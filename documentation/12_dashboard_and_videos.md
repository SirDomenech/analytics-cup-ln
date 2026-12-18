# 12. Dashboard and failure videos

This file documents the two deliverables built on top of the framework: the player-rating dashboard and the whiteboard videos of failure cases.

## 12.1 Dashboard "Defense ratings by role"

Source: `dashboard/defense_ratings/` (see its README for definitions, files and how to rebuild).

Chain of data: `marco_pipeline.py` -> `shows_roles_fases.csv` (615 actions) -> per-role, per-player expansion `jugador_rol_acciones.csv` -> `build_dashboard_data.py` -> `ratings.csv`, `roles.csv`, `coverage.csv` (+ `cases.csv`).

Decisions taken, in order:
1. **Main metric: first-failure rate** (first failures over actions in the role), because it follows the framework's "first responsible" rule and needs no model.
2. **Minimum sample: 10 actions official, 5 visible as indicative.** Below 5 the player is hidden.
3. **Adjustment**: shrink towards the role average with K = 10, otherwise a player with 5 clean actions would look perfect.
4. **Rating 1-5** from quintiles of the adjusted rate within each role. Goalkeeper, Last and Next have rare first failures, so many players tie.
5. **Player average rating** weighted by actions in each role.
6. **Role cards show the share of all first failures** (adds to 100 %) and, under it, the rate inside the role (does not add to 100). The first version showed only the rate and looked wrong.
7. **Top 10 overall** (no role split) at the top, filters first, role detail below.
8. **Coverage**: SkillCorner's `bhrDefType` (ball defender) and `scrDefType` (screener defender) from the `picks` events. Within shows: over 445 actions, 50 first failures (11.2 %); under 101 and 3 (3.0 %).
9. **Anonymous version** for the entry: no names, teams as letters, no positions.

## 12.2 Whiteboard videos (failure cases)

Scripts: `framework_analysis/pizarra_v4.py` (court), `pizarra_v5.py` (clip format), `pizarra_lote.py` (batch), with `jugadas_ejemplo.py`, `jugadas_video.py` and `jugadas_media.py` (case selection, reasons and labels).

- Half court in feet (baseline x = 47, hoop x = 41.75), attack orange, defence white, roles as acronyms (BD, SD, N, GK, L, H, S).
- Notation: off-ball movement = continuous arrow; pass = dashed arrow; dribble = wavy arrow; screen = line ending in a T bar.
- Orange ring on the ball holder (attackers only, removed once the shot starts); orange dot at the real ball position; red X fixed at the failure point only during the pause.
- Slow motion, 2 s pause at the failure, 3 s hold at the end.
- Stages: 1 Screen, 2 Error (role), 3 Ball circulation, 4 Shot (if any), 5 Outcome.
- The batch makes one clip per (first responsible role, first failure motive): 29 clips. The two well-defended cases need a separate format (no failure stage).
- Players appear only as roles. No names.
- Paths are set at the top of each script (`EV` events, `TR` tracking, output folder). Tracking is not in the repository.

Run order: `python pizarra_lote.py` (about 20 s per clip). The clips are not stored in the repository.

## 12.3 Open items
- Snowball link value: +0.18 (section 9 body, p = 0.04) against +0.26 (summary, p = 0.008) in `marco_teorico.md`.
- Phase 3 defensive rebound: 36 % in `shows_roles_fases.csv` against 69.4 % in the framework.
- Hoop x: 40.76 in the pipeline against 41.75 in the drawn court.
- Canonical list of failure motives (red de ventajas capture against CSV).
- Anonymous dashboard: decision on teams pending (letters used for now).
