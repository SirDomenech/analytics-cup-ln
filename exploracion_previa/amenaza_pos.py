import os, json, glob, gzip, re
import numpy as np, pandas as pd
from scipy import stats
import statsmodels.api as sm
DATA = '/mnt/user-data/uploads'
AGG = '/mnt/user-data/attachments/3e220f99-e015-5b77-a683-a8764405db8e/eed96037-acb_shotsaggregates_20252026_1.csv'
GAMES = ['191313','114086','114099','114169','114234','114243','178442','179612','184439','188630']
RNG = np.random.default_rng(2026)
def find(g, k): return sorted(glob.glob(os.path.join(DATA, f'{g}_{k}*')))[0]

agg = pd.read_csv(AGG)
agg = agg[agg.attempts >= 10][['player_id','player_name','attempts','three_pt_percentage','efg_percentage','points_per_shot','cns_three_fg_percentage','contested_three_fg_percentage']].copy()
print('Jugadores con >=10 tiros en agregados:', len(agg))

def leer(game, frames):
    need = set(frames); pos = {}; spd = {}; ball = {}
    path = find(game, 'tracking_data'); op = gzip.open if path.endswith('.gz') else open
    rx = re.compile(r'"frameIdx": (\d+)')
    with op(path, 'rt') as f:
        for line in f:
            m = rx.search(line[:60])
            if m and int(m.group(1)) in need and '"homePlayers": []' not in line[:400]:
                x = json.loads(line); fr = int(m.group(1))
                pl = x['homePlayers'] + x['awayPlayers']
                pos[fr] = {q['playerId']: np.array(q['xyz'][:2]) for q in pl}
                spd[fr] = {q['playerId']: q.get('speed') for q in pl}
                ball[fr] = np.array(x['ball']['xyz'][:2]) if x.get('ball') and 'xyz' in x['ball'] else None
    return pos, spd, ball

# residuo
rows = []
for g in GAMES:
    ev = json.load(open(find(g, 'dynamic_events')))
    for s in ev['shots']:
        if None in (s['shotQuality'], s['distance'], s['closestDefDist'], s['contestLevel']): continue
        rows.append(dict(shot=s['id'], sq=s['shotQuality'], dist=s['distance'], contest=s['contestLevel'], three=float(bool(s['three'])), cdd=s['closestDefDist']))
S = pd.DataFrame(rows)
from sklearn.linear_model import LinearRegression
X = pd.get_dummies(S[['contest']], drop_first=True).astype(float); X['dist']=S.dist; X['three']=S.three; X['cdd']=S.cdd
S['residuo'] = S.sq - LinearRegression().fit(X, S.sq).predict(X)

items = []
for g in GAMES:
    ev = json.load(open(find(g, 'dynamic_events')))
    ch = {c['id']: c for c in ev['chances']}
    pas = {}
    for q in ev['passes']:
        if q['startFrame'] is None or q['endFrame'] is None: continue
        pas.setdefault(q['chanceId'], []).append(q)
    mus = {}
    for m in ev['matchups']: mus.setdefault(m['chanceId'], []).append(m)
    shots = {}
    for s in ev['shots']: shots.setdefault(s['chanceId'], []).append(s)
    for p in ev['picks']:
        c = ch.get(p['chanceId'])
        if c is None: continue
        f0, bh = p['frame'], p['ballhandlerId']
        pl = sorted([q for q in pas.get(p['chanceId'], []) if q['passerId'] == bh and f0 <= q['startFrame'] <= f0 + 100], key=lambda z: z['startFrame'])
        if not pl: continue
        q = pl[0]
        sh = sorted([s for s in shots.get(p['chanceId'], []) if s['startFrame'] is not None and s['startFrame'] >= q['startFrame'] and s['shotQuality'] is not None], key=lambda s: s['startFrame'])
        if not sh: continue
        sh = sh[0]
        items.append(dict(game=g, shot=sh['id'], t1=q['startFrame'], fs=sh['startFrame'], rec=q['receiverId'], shooter=sh['shooterId'],
                          scr=p['scrDefType'], bhr=p['bhrDefType'], dfn=c['defPlayerIds'], mus=mus.get(p['chanceId'], []), dist=sh['distance']))
I = pd.DataFrame(items).merge(S[['shot','residuo']], on='shot', how='inner')
print('Bloqueos con pase, tiro y residuo:', len(I))

pos, spd, ball = {}, {}, {}
for g in GAMES:
    fr_ = set()
    for r in I[I.game==g].itertuples(): fr_.update(range(r.t1, r.fs+1)); fr_.add(r.fs-12)
    a, b, c_ = leer(g, fr_)
    pos.update({(g,k):v for k,v in a.items()}); spd.update({(g,k):v for k,v in b.items()}); ball.update({(g,k):v for k,v in c_.items()})

def asig(mus, defn, fr):
    for m in mus:
        if m['startFrame'] is not None and m['startFrame'] <= fr <= m['endFrame'] and m['defPlayerId'] == defn: return m['offPlayerId']
    return None

rows = []
for r in I.itertuples():
    g = r.game
    bt = ball.get((g, r.t1)); P1 = pos.get((g, r.t1), {}); P05 = pos.get((g, r.fs-12), {}); Pf = pos.get((g, r.fs), {})
    s05 = P05.get(r.shooter)
    if bt is None or s05 is None or r.rec not in P1: continue
    lado = np.sign(bt[1])
    no_rec = [x for x in r.dfn if asig(r.mus, x, r.t1) != r.rec and x in P1]
    # ayudas: entra a <6 pies del receptor entre pase y tiro
    helpers = {}
    for x in no_rec:
        for fr in range(r.t1, r.fs+1):
            a = pos.get((g,fr),{}).get(x); b = pos.get((g,fr),{}).get(r.rec)
            if a is not None and b is not None and np.linalg.norm(a-b) < 6:
                helpers[x] = 'fuerte' if np.sign(P1[x][1]) == lado else 'debil'; break
    for tipo in ['fuerte','debil']:
        cands = [x for x,t in helpers.items() if t==tipo and x in P05]
        if not cands: continue
        d05 = {x: float(np.linalg.norm(P05[x]-s05)) for x in cands}
        x = min(d05, key=d05.get)
        c1 = int(d05[x] <= 6)
        m = asig(r.mus, x, r.t1)
        libre = np.nan
        if m is not None and m in Pf:
            others = [float(np.linalg.norm(Pf[y]-Pf[m])) for y in r.dfn if y != x and y in Pf]
            libre = float(min(others) > 6) if others else np.nan
        c2 = np.nan if np.isnan(libre) else int(libre == 0)
        dm_t1 = float(np.linalg.norm(P1[m]-P1[x])) if (m is not None and m in P1) else np.nan
        rows.append(dict(game=g, shot=r.shot, tipo=tipo, shooter=r.shooter, c1=c1, c2=c2, buena=int(c1==1 and c2==1) if not np.isnan(c2) else np.nan,
                         residuo=r.residuo, dist=r.dist, d_balon_t1=float(np.linalg.norm(P1[x]-bt)), d_aro_t1=float(np.linalg.norm(P1[x]-np.array([40.75 if P1[x][0]>=0 else -40.75,0.0]))),
                         vel_t1=spd.get((g,r.t1),{}).get(x), dist_propia_t1=dm_t1, dist05=d05[x]))
H = pd.DataFrame(rows)
H['game'] = H.game.astype(str)
H.to_csv('/home/claude/ac/amenaza_pos.csv', index=False)

# unir con amenaza del tirador (agregados)
H = H.merge(agg, left_on='shooter', right_on='player_id', how='left')
print('Ayudas con tirador en agregados (>=10 tiros):', H.player_id.notna().sum(), 'de', len(H))
H.to_pickle('/home/claude/ac/amenaza_pos.pkl')
