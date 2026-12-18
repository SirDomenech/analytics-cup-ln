# 1. Data and preparation

## 1.1 What data we use

Only the SkillCorner open data of the contest: 10 ACB 2025-26 games.

| Source | File | Use |
|---|---|---|
| Events | `{game}_dynamic_events*.json` (in `data/skillcorner_open_data/json/`) | Picks (`picks`), passes, shots, touches, drives (`drives`), matchups (`matchups`), rebounds, fouls, free throws, turnovers |
| Tracking | `{game}_tracking_data.jsonl.gz` (25 fps, ~550 MB; not in the repository) | Position of the 10 players and the ball in every frame |

Games: 191313, 114086, 114099, 114169, 114234, 114243, 178442, 179612, 184439, 188630.

We use no season aggregates and no external data.

## 1.2 Which picks are included

- Direct picks (`picks`) with `scrDefType = show`: **615**.
- Exactly three defenders matched outside the 2v2 are needed, with a tracking position in the pick frame. This holds in **608**; the remaining 7 are left out (`roles_ok = False`).
- We only analyse the show because it is the coverage with enough sample; ice, blitz, drop and switch have very few cases.

## 1.3 Coordinates: the main problem when joining events and tracking

Events and tracking do not use the same system:

| | Events | Tracking |
|---|---|---|
| Attacking direction | Normalised: the offence always attacks towards negative x | Real: each team attacks a different hoop depending on the period |
| y axis | Inverted with respect to the tracking | Real |

Consequences and fixes:

1. **Hoop.** When the hoop was taken from the event coordinates, distances to the hoop came out at about 60 feet, which is impossible. The hoop is now taken from the tracking: `HOOP_X = 40.76` feet from the centre (FIBA court: 14 m − 1.575 m), with the sign of the half court where the ball handler is in the pick frame.
2. **y axis.** When a position comes from an event (for example `receiverLoc` of a pass) and is compared with the tracking, `−y` is used.

## 1.4 The pick frame

The `frame` field of the pick is the moment of contact. At that instant the ball handler is already almost on the screener's line (median: 2.6 feet). That is why the side of the play is not measured there but 1 s earlier (25 frames): see [02_roles.md](02_roles.md).

## 1.5 Reading the tracking

The tracking is heavy. `leer_tracking` in `marco_pipeline.py` reads the file line by line and only parses the frames that are requested: it extracts the frame number from the first characters of the line without parsing the whole JSON. It returns `{frame: {playerId: (x, y), 'ball': (x, y)}}`.

The pipeline makes two reads per game:
1. The pick frames and 1 s before them (roles).
2. The Phase 1 and Phase 2 windows (line crossing, recovery, help, drops).

## 1.6 Possession timeline

For each possession, `linea_tiempo` sorts passes, shots, turnovers, drives and picks by frame. The phases are walked along this timeline.

## 1.7 Court regions

SkillCorner labels regions. We use:
- **Paint:** `key` and `ra` (restricted area).
- **Corner:** any region whose name contains `corner`.

For the Next role we also need to know from the tracking whether an attacker is in the corner: `x` more than 32 feet from the centre (less than about 14 feet from the baseline) and `|y|` of 17 feet or more.

## 1.8 Python

Python 3.11 with pandas, numpy 2.3 and scipy 1.16. We use neither statsmodels nor scikit-learn: the models with clustered errors, the resampling, the ridge regression and the logistic regressions are programmed with numpy and scipy.
