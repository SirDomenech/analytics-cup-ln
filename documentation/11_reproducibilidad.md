# 11. Reproducibility

## 11.1 Environment

- Python 3.11 with pandas, numpy (2.3) and scipy (1.16). On Windows: `py -3.11`.
- Events and tracking: not in the repository. Download the competition data from SkillCorner Open Data (tracking is about 550 MB) into `data/skillcorner_open_data/json/` and `data/skillcorner_open_data/tracking/`. The scripts look for it recursively in the folder they are given.

## 11.2 Execution order

From `framework_analysis/`, with `<events>` = events folder, `<tracking>` = tracking folder and `<output>` = results folder:

| Step | Command | Produces |
|---|---|---|
| 1 | `py -3.11 marco_pipeline.py <events> <tracking> <output>` | `shows_roles_fases.csv` |
| 2 | `py -3.11 poa.py <events> <output>/shows_roles_fases.csv <output>` | `poa_coeficientes.csv`, `poa_acciones.csv` and the on-screen report |
| 3 | `py -3.11 red_ventajas.py <events> <output>/shows_roles_fases.csv red_ventajas.html <output>/poa_coeficientes.csv` | `red_ventajas.html` (uses `poa_acciones.csv` from the same folder for the expected points) |
| 4 | `py -3.11 diagrama_flujo.py <output>/shows_roles_fases.csv flujo_ventajas.html` | `flujo_ventajas.html` |
| 5 | `py -3.11 estadistica.py <output>/shows_roles_fases.csv` | Task tests (on screen) |
| 6 | `py -3.11 fase2_profundo.py <events> <tracking> <output>/shows_roles_fases.csv` | `shows_roles_fases_fase2.csv` and Phase 2 consequences |
| 7 | `py -3.11 cadena.py <events> <tracking> <output>/shows_roles_fases.csv <output>/shows_roles_fases_fase2.csv` | `shows_roles_fases_cadena*.csv` and the snowball links |
| 8 | `py -3.11 etiquetas.py <events> <tracking> <output>` | `etiquetas_tiros.csv`, `etiquetas_drives.csv` |
| — | `py -3.11 origen_toques_pintura.py …` | Auxiliary analysis of the origin of paint touches (stage 2) |

Steps 1, 6, 7 and 8 read the tracking and take several minutes. The others are fast.

## 11.3 Notebook

`submission/analytics_cup_roles.ipynb` runs all the steps above in order and shows every figure of the entry, including the label check and the PoA robustness. Variables: `SC_EVENTOS`, `SC_TRACKING` and `SC_SALIDA` (default `results/`, ignored by git). Steps already done are not repeated unless `REHACER = True`. `submission/executed_roles.ipynb` is the executed version.

## 11.4 Environment variables

| Variable | Values | Effect |
|---|---|---|
| `CRITERIO_TIRO` | `nivel` (default), `nivel_tipo`, `valor` | Well-defended shot criterion in Phase 1 (see [07_poa.md](07_poa.md)) |
| `POA_OBJETIVO` | `xp` (default), `pts` | PoA target: expected points or real points. With `pts`, the files come out with the `_pts` suffix. |
| `MARGEN_LINEA` | feet (default 0) | Margin for the crossing of the screen line |

## 11.5 Main columns of `shows_roles_fases.csv`

| Column | What it is |
|---|---|
| `game`, `pick`, `possession`, `frame` | Identification of the pick |
| `roles_ok` | Has the five roles assignable |
| `next`, `goalkeeper`, `last`, `sin_rol` | Id of the defender in each role |
| `next_atac`, `gk_atac`, `last_atac`, `sin_rol_atac` | Id of his attacker |
| `sin_next`, `lado` | Play without Next; side of the play (+1 / −1) |
| `f1_exito`, `f1_motivo` | Result and reason of Phase 1 |
| `hay_pase_fuera`, `pase_bloq` | There was a pass out; there was a pass to the screener |
| `f2_exito`, `f2_toque`, `f2_liberado`, `f2_fin`, `f2_ini`, `f2_fin_frame` | Result, reason and frames of Phase 2 |
| `tiro`, `f3_exito`, `f3_motivo`, `ventaja_rebote` | First shot and Phase 3 (not analysed) |
| `t_bloq`, `t_bal`, `t_next`, `t_next_esquina`, `t_last`, `t_gk` | Failure of each Phase 1 task (1 = fails) |
| `t2_*` | Failure of each Phase 2 task |
| `cruza_linea`, `linea_estado`, `linea_ayuda` | Crossing of the line and whether it is used |
| `pase_estado`, `pase_ayuda` | Clean pass to the screener and whether it is used |
| `rebasan_bal` | `blowby` of the ball handler (recorded, does not count) |
| `recup_estado`, `recup_seg`, `f2_seg`, `recup_d_ini`, `recup_d_fin` | Screener defender's recovery |
| `caida_antes`, `caida_despues` | Pass to the drop before or after recovering |
| `secuencia` | JSON list `[frame, role, reason]` of all failures and outcomes, in order |
| `n_fallos`, `n_ventajas` | Number of events and of advantages (without outcomes) |
| `fracaso_accion`, `primer_responsable`, `primer_motivo`, `primer_frame` | Failure of the action and its first responsible |

## 11.6 Privacy before publishing

According to the repository README, before publishing, player names, court positions and raw SkillCorner data must be removed. The output CSVs contain player ids and frames: they are not published. The HTML files only show roles and counts.

## 11.7 Dashboard and videos

The dashboard data (`build_dashboard_data.py`) and the whiteboard video scripts (`pizarra_*.py`) are documented in [12_dashboard_and_videos.md](12_dashboard_and_videos.md) and in `dashboard/defense_ratings/README.md`. The new dashboard in the repository is anonymous.
