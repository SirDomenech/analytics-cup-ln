# Analytics Cup 2.0 - Building an aggressive pick-and-roll defense: from the definition to the working tool

**Submission material**
- Video (3 min): https://www.youtube.com/watch?v=xvtszixCXzk
- Interactive dashboard: https://sirdomenech.github.io/defense-ratings-dashboard/
- Repository: https://github.com/SirDomenech/analytics-cup-ln

## Question

When a defence shows on a pick-and-roll, where does it lose the action, who loses it, and what does each mistake cost in points? We turn a coach's language into tracking-based rules and price each advantage the offence gains in points. Intervals are 95 % from a game bootstrap.

## Data

SkillCorner data provided for the competition only: 25 fps tracking and events from 10 ACB 2025-26 games. We analyse the 615 ball screens defended with a show; 608 have all five roles assignable. No external data is used.

## Framework

**Roles.** Besides the two 2-on-2 defenders, the other three get a role when the screen is set:
- **Next:** the play-side defender whose man is closest to the ball handler. Denies the pass to that side.
- **Goalkeeper:** the one closest to the line between screener and rim. Picks up the roll.
- **Last:** the remaining defender, on the weak side. Denies the pass behind the defence.

**Phases.**
1. **Phase 1 (2-on-2):** from the screen to the first pass out. The defence wins if the 2-on-2 dies, forces a well-defended shot, or the receiver of the pass out gets nothing on his first action.
2. **Phase 2 (ball out):** until the advantage dies. The defence wins if there is no paint touch and no open shot.
3. **Phase 3 (shot):** the defence wins with a defensive rebound, or a dead ball in its favour. It loses with a made basket, an offensive rebound or a ball gained by the offence.

**Tasks and advantages.** Each role has concrete tasks. When one fails, the offence gains an advantage, counted only if the offence exploits it. For example, a late recovery counts only if the screener then receives alone or a paint touch follows. Outcomes are not advantages; they tell us who conceded them.

**PoA (points of attack).** The points an advantage adds to its action. Estimated by ridge regression of expected points (shot quality × 2 or 3, plus free throws made) on all advantages at once; the penalty is chosen by leave-one-game-out validation.

## Results

**1. The show holds in the 2-on-2 but struggles once the ball is out.** The defence wins Phase 1 in 67 % of screens and Phase 2 in 44 %. Overall, 281 of 608 actions (46 %) end with a clear offensive advantage.

**2. The show is lost through the pass to the screener.**

| Advantage | Role that fails | Times | PoA (points) [95 % CI] |
|---|---|---|---|
| His man receives the pass out and attacks | Next | 23 | **+0.31** [+0.04; +0.62] |
| Clean pass to the screener | Ball defender | 80 | **+0.28** [+0.15; +0.41] |
| Screener receives alone in the paint | Goalkeeper | 29 | **+0.24** [+0.04; +0.49] |
| Pass behind the defence | Last | 10 | +0.20 [−0.05; +0.41] |
| Ball handler turns the corner of the screen | Screener's defender | 60 | +0.06 [−0.08; +0.19] |
| Late recovery by the screener's defender | Screener's defender | 58 | +0.12 [−0.01; +0.25] |

The clean pass to the screener is the most frequent costly mistake: it adds 0.28 points and lowers Phase 1 success from 69 % to 52 % (p = 0.004).

**3. Advantages snowball.** With no offensive advantage, the defence wins 65 % of actions and the offence scores 0.63 expected points per action. With one advantage, the defence wins 39 % and the offence scores 0.89; with three or more, the defence wins 8 %. Breaking the show forces a help defender (+43 percentage points, p < 0.001), and each extra link adds 0.26 points (p = 0.008). Losing Phase 2 costs +0.64 points per action (p = 0.001).

**4. The chain forks at the catch.** Every 5 more feet of space at the catch of the pass out raises the open shot by 20 percentage points and lowers the paint touch by 16.

**5. No evidence that the show rebounds worse (Phase 3).** The show's defensive rebound rate is 69.4 % against 74.1 % for other coverages (−4.7 points, 95 % CI −14.1 to +4.6; 160 and 247 missed shots with a recorded rebound). Standardised for screen type it is −4.3 points (CI −14.3 to +5.3).

**6. Arriving late is not a failure if nobody punishes it.** When the screener's defender recovers late and the offence does not exploit it, the defence loses Phase 2 27 % of the time; when it does, 83 %.

## Limitations

- **Ten games.** These are trends to coach from, not league-wide conclusions. The PoA of advantages with fewer than 15 cases is imprecise.
- **Association, not causation.**
- **Exploratory rules.** Some were set after seeing the data (which shot counts as well defended, when an advantage is exploited). P-values are exploratory.
- **Circularity in Phase 2.** Its tasks and failure are defined by the paint touch and the open shot. They assign responsibility; they are not evidence.
- **PoA prices, it does not predict.** It predicts unseen games only 5 % better than the mean.

## Reproducibility

Python 3.11, no proprietary software. In a clean environment:

```
git clone https://github.com/SirDomenech/analytics-cup-ln && cd analytics-cup-ln
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# data: https://github.com/SkillCorner/opendata-basketball (data/matches/<gameId>/)
# put *_dynamic_events.json and *_game_data.json in data/skillcorner_open_data/json/
# and *_tracking_data.jsonl.gz in data/skillcorner_open_data/tracking/
# (flat or in the per-game subfolders as downloaded: both work)
cd framework_analysis
python marco_pipeline.py ../data/skillcorner_open_data/json ../data/skillcorner_open_data/tracking ../results
python poa.py ../data/skillcorner_open_data/json ../results/shows_roles_fases.csv ../results
```

The notebook `submission/analytics_cup_roles.ipynb` reproduces all figures; `documentation/11_reproducibilidad.md` lists every step. Rules and results: `marco_teorico.md` (sections 2 and 9). The whiteboard video scripts also need `ffmpeg` (open source). Complementary material: the player-rating dashboard (`dashboard/defense_ratings/`) and whiteboard videos in `presentation/`.
