# Where each folder and file comes from

Repository of the team for the SkillCorner Analytics Cup 2.0 (ACB 2025-26 basketball, Europe region).

| Folder / file | What it is | Origin |
|---|---|---|
| `README.md`, `LICENSE.md`, `requirements.txt` | Entry README, MIT licence, Python dependencies | **Miguel Domenech and Lluis Navarro** (written with Claude) |
| `data/` | Empty on purpose: the SkillCorner data goes here (see `data/README.md`) | **SkillCorner Open Data**, not redistributed |
| `references/attachment.txt`, `references/attachment-cff63a27.txt` | Contest rules and SkillCorner Open Data README | **Official SkillCorner contest documentation** |
| `references/1795*_image.png` | Working screenshots | **Miguel Domenech** |
| `marco_teorico.md`, `documentation/` | Framework and step-by-step documentation | **Created with Claude** for Miguel and Lluis Navarro |
| `framework_analysis/` | Pipeline (roles, phases, tasks, advantages, PoA, rebound), dashboard data builder, whiteboard video scripts, and the CSV they produce (player ids only) | **Created with Claude** from SkillCorner data |
| `dashboard/defense_ratings/` | Dashboard "Defense ratings by role": page, anonymous data, README. Logos belong to Last Number Data, PySport and SkillCorner | **Created with Claude** |
| `submission/` | Notebooks that reproduce the figures, roles script, run log | **Created with Claude** |
| `presentation/` | Slides of the entry | **Created with Google Slides** |

## Notices
- Only the SkillCorner data provided for the competition is used. No season aggregates or other data.
- SkillCorner data is not redistributed in this repository. Credit: SkillCorner.
- Videos (.mov/.mp4) are not in the repository. The whiteboard clips are regenerated with `framework_analysis/pizarra_lote.py`.
