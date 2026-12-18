# Analysis documentation: defending the direct pick-and-roll with a show

This folder documents from start to finish what we did, how and why. It is meant so that anyone on the team (or a technical reviewer) can understand every rule, reproduce every figure and know which decisions were made and in what order.

`marco_teorico.md`, at the root of the repository, is the working document where we defined the framework. Its section 9 summarises the rules in force. This folder expands it with implementation detail, methods and the full history.

Note on language: the code keeps its original Spanish identifiers (function and column names such as `leer_tracking`, `asignar_roles`, `linea_tiempo`) and the reason labels the scripts write to the output files (for example `A: pérdida`). The documentation quotes them literally and explains them in English.

Note on names: the folders have English names (`documentation/`, `framework_analysis/`, `data/`, ...). The file names inside keep their original Spanish names (for example `marco_teorico.md`, `09_resultados.md`, `shows_roles_fases.csv`).

## How to read it

| Document | What it contains |
|---|---|
| [01_datos_y_preparacion.md](01_datos_y_preparacion.md) | SkillCorner data used, coordinate systems, the hoop and problems solved when joining events and tracking |
| [02_roles.md](02_roles.md) | How Next, Goalkeeper and Last are assigned in each pick |
| [03_fases.md](03_fases.md) | When each phase starts and ends, and when the defence wins it |
| [04_tareas_y_ventajas.md](04_tareas_y_ventajas.md) | When each role fails, what an advantage is and when it counts as used |
| [05_atribucion_y_desenlaces.md](05_atribucion_y_desenlaces.md) | First responsible, outcomes and the difference between advantage and outcome |
| [06_metodos_estadisticos.md](06_metodos_estadisticos.md) | Models, clustered errors, resampling, circularity |
| [07_poa.md](07_poa.md) | PoA (points of attack): definition, estimation, validation and robustness |
| [08_etiquetas_skillcorner.md](08_etiquetas_skillcorner.md) | Check of `contestLevel`, `blowby` and `shotQuality` against the tracking |
| [09_resultados.md](09_resultados.md) | All current results, with their intervals |
| [10_historial_de_decisiones.md](10_historial_de_decisiones.md) | Every decision in order: what changed, why and what effect it had |
| [11_reproducibilidad.md](11_reproducibilidad.md) | Scripts, commands, output files and columns |
| [12_dashboard_and_videos.md](12_dashboard_and_videos.md) | Player-rating dashboard, coverage and whiteboard failure videos |

## The analysis in five lines

1. We take the 615 direct pick-and-rolls defended with a show in 10 ACB 2025-26 games (608 with all five roles assignable).
2. The three defenders who are not in the 2v2 get a role: Next, Goalkeeper or Last.
3. We split each action into phases (2v2, ball out, shot) and define when the defence wins each one.
4. Each role has tasks; when one fails and the offence takes advantage of it, the offence gains an advantage.
5. PoA puts a price in expected points on each type of advantage; the advantage network shows how they chain together.

## Conventions

- Distances in feet (as in the SkillCorner tracking); times in seconds or frames (25 frames = 1 s).
- "Ball defender" is the defender of the ball handler; "screener defender", the defender of the screener.
- Success percentages are always from the defence's point of view.
- CI = 95 % confidence interval.
