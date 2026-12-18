# Defense ratings by role (dashboard)

Part of the Analytics Cup 2.0 entry "Building an aggressive pick-and-roll defense: from the definition to the working tool".

Dashboard of the entry. It rates the defenders of the show in the direct pick-and-roll, role by role, from the framework in `marco_teorico.md`. Data: SkillCorner Open Data, 10 ACB 2025-26 games, 615 show actions.

**This repository holds the anonymous version.** Players are `Player 001...`, teams `Team A...` and court positions are removed. The named version is internal and is not stored here.

## What it shows
1. **Header**: logos of Last Number Data, PySport and SkillCorner, and five headline metrics: show actions (615), share of actions with a first failure by one of the five roles, players rated, and the first-failure rate of the ball defender going over and going under.
2. **Filters** (team and sample size), applied to everything below.
3. **Overall rankings** tab: Top 10 overall. Every player once, rating averaged over his roles and weighted by his actions. Players need 10+ actions in total. Ties go to the lower adjusted first-failure rate.
4. **Rankings by role** tab: five role cards, a coverage table and a ranking table for the selected role. Sort any column with its header. The first column is the rank under the current sort and filters. Click a player to open his card.
5. **Player profile** tab: pick a team and a player from the drop-downs (or use the arrows) to see his average rating, roles, coverage and the cases where he failed first. Click a role to see his cases in it.
6. **Player card** (pop-up, opens where you click a player): header with previous/next arrows (also the left and right keys), a drop-down to jump to any player, and three tabs: Overview, Coverage and Cases. "Compare" adds the player to the comparison and "Full profile" opens the Player profile tab.
7. **Compare players** tab: up to three players side by side, with a rating-by-role matrix.

## How to open it
- **Official version:** `dashboard/defense_ratings/page/index.html`. A single file with the data inside and no account needed. Download it and open it in a browser, or serve it with GitHub Pages or any static host.
- `page/source_claude_runtime.html` and `data/` are the source of the version built on Claude, kept for reference.

## Definitions
| Term | Definition |
|---|---|
| Action | One show action (615). Roles are assigned from tracking one second before the screen. |
| First failure | The role that fails first in the action (the "primer responsable" of the framework). |
| First-failure rate | First failures divided by the player's actions in that role. Lower is better. |
| Role share | A role's first failures divided by the first failures of the five roles (BD 21.1, SD 40.2, N 10.5, GK 13.5, L 14.7 = 100 %). Role cards show this share and, below it, the rate inside the role (BD 9.1, SD 17.4, N 7.1, GK 5.9, L 6.4 %), which does not add to 100. |
| Adjusted rate | `(first failures + 10 x role rate) / (actions + 10)`: pulls small samples towards the role average. |
| Rating 1-5 | 5 minus the number of quintile cuts (20, 40, 60, 80 %) that the adjusted rate exceeds. Cuts come from official players, or from all shown players if fewer than 8 are official. 5 = fewest first failures. |
| Sample | Official: 10+ actions in the role. Indicative: 5-9. Fewer than 5: not shown. |
| Average rating (card) | Rating per role weighted by the player's actions in that role. |
| Coverage | SkillCorner pick tags. Ball defender: over, under, switch, ice, blitz. Screener defender: show, soft, switch, ice, blitz, none. Inside the show sample the ball defender only goes over (445 actions, 11.2 % first failure) or under (101 actions, 3.0 %); the screener defender is always "show". Other coverages come from the other picks of the 10 games and are shown as context (picks defended) without a rate. |

## Limits to keep in mind
- Goalkeeper, Last and Next first failures are rare, so many players tie at 0 % and the rating bands are uneven. Next has only 2 official players.
- Over versus under rests on 101 under actions: treat it as a lead, not a result.
- Ten games. Read every rating as a prompt to watch the cases, not as a verdict.

## Files
| Path | What it is |
|---|---|
| `page/index.html` | Page source (HTML, CSS and JavaScript, logos embedded). It uses the `dash` runtime of a Claude Data-type artifact (`dash.data`, `dash.calc`, `dash.draw`), so it renders inside that artifact, not as a standalone file. |
| `data/ratings.csv` | One row per player and role with 5+ actions: actions, first failures, rate, 95 % Wilson interval, role average, adjusted rate, rating, sample. |
| `data/roles.csv` | One row per role: actions, first failures, rate, share. |
| `data/coverage.csv` | One row per player, role and coverage: picks defended, show actions, first failures. |
| `data/cases.csv` | One row per player, role and action: whether he failed first, the motive (English) and the outcome. |

## Rebuild the data
```
python framework_analysis/build_dashboard_data.py \
  --res framework_analysis \
  --events "data/skillcorner_open_data/json/*_dynamic_events*.json" \
  --roster <private roster.csv: playerId,nombre,equipo,posicion_cancha> \
  --out dashboard/defense_ratings/data --anonymous
```
`ratings.csv`, `roles.csv` and `coverage.csv` are rebuilt exactly. `cases.csv` was produced once in the working session (the Spanish motives of `primer_motivo` translated to English, 8 outcome labels) and is shipped as is. Without `--anonymous` the script writes names, teams and positions: keep that output out of the repository.

## Publish
Upload `page/index.html` as the page of a Claude Data-type artifact and the four CSV files as its datasets (`ratings`, `roles`, `coverage`, `cases`). The page expects those four dataset ids and the columns above.
