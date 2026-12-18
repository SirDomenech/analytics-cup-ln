# Repository guide - Building an aggressive pick-and-roll defense: from the definition to the working tool

Working repository of Miguel Domenech and Lluis Navarro for the SkillCorner Analytics Cup 2.0 (basketball, Europe). The entry studies where and why a defence loses the direct pick-and-roll when it shows, by defensive role and by phase, and prices each advantage in points (PoA). Data: SkillCorner Open Data, 10 ACB 2025-26 games, 615 show actions. See `SOURCES.md` for where every file comes from.

## Where to start
| You want to... | Open |
|---|---|
| Read the entry (1,000-word README) | `README.md` (repository root), with `LICENSE.md` |
| Understand the framework (roles, phases, tasks, advantages) | `marco_teorico.md` (sections 2 and 9) |
| Check every rule, method and figure in detail | `documentation/` (start at `documentation/README.md`) |
| Use the player ratings dashboard | `dashboard/defense_ratings/README.md` |
| Re-run the analysis | `documentation/11_reproducibilidad.md` and `framework_analysis/` |
| See how the failure videos were made | `documentation/12_dashboard_and_videos.md` |

## Structure
- `README.md`, `LICENSE.md`, `requirements.txt` (repository root): the entry README, MIT licence and Python dependencies.
- `submission/`: notebooks that reproduce the figures, roles script and run log.
- `marco_teorico.md` (theoretical framework): working framework document. Section 9 has the rules in force.
- `documentation/`: step-by-step documentation (all in English; the file names inside keep their original Spanish names).
- `framework_analysis/`: pipeline and analysis scripts for the framework, the dashboard data builder (`build_dashboard_data.py`) and the whiteboard video scripts (`pizarra_*.py`, `jugadas_*.py`), plus the two CSV they read (`shows_roles_fases.csv`, `jugador_rol_acciones.csv`).
- `dashboard/defense_ratings/`: current dashboard, "Defense ratings by role" (anonymous): page source, data and README.
- `data/`: where the SkillCorner data goes (not included; see `data/README.md`).
- `references/`: contest rules and working screenshots.

## Rules of the data
- Only the SkillCorner data provided for the competition is used. Season aggregates (`acb_shotsaggregates_20252026`) and any other data are not used.
- The SkillCorner data (events, tracking) is not redistributed here.
- Player and team names come from the SkillCorner Open Data. The public dashboard shows them (an anonymous version is also published); the CSV files in `dashboard/defense_ratings/data/` are anonymous.
