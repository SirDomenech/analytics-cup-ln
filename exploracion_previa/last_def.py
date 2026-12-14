import os, json, glob, gzip, re
import numpy as np, pandas as pd
from scipy import stats
import statsmodels.api as sm
from sklearn.linear_model import LinearRegression
DATA = '/mnt/user-data/uploads'
GAMES = ['191313','114086','114099','114169','114234','114243','178442','179612','184439','188630']
RNG = np.random.default_rng(2026)
def find(g, k): return sorted(glob.glob(os.path.join(DATA, f'{g}_{k}*')))[0]
def leer(game, frames):
    need = set(frames); pos = {}; ball = {}
    path = find(game, 'tracking_data'); op = gzip.open if path.endswith('.gz') else open
    rx = re.compile(r'"frameIdx": (\d+)')
    with op(path, 'rt') as f:
        for line in f:
            m = rx.search(line[:60])
            if m and int(m.group(1)) in need and '"homePlayers": []' not in line[:400]:
                x = json.loads(line); fr = int(m.group(1))
                pos[fr] = {q['playerId']: np.array(q['xyz'][:2]) for q in x['homePlayers'] + x['awayPlayers']}
                ball[fr] = np.array(x['ball']['xyz'][:2]) if x.get('ball') and 'xyz' in x['ball'] else None
    return pos, ball

rows = []
for g in GAMES:
    ev = json.load(open(find(g, 'dynamic_events')))
    for s in ev['shots']:
        if None in (s['shotQuality'], s['distance'], s['closestDefDist'], s['contestLevel']): continue
        rows.append(dict(shot=s['id'], sq=s['shotQuality'], dist=s['distance'], contest=s['contestLevel'], three=float(bool(s['three'])), cdd=s['closestDefDist']))
S = pd.DataFrame(rows)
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
        items.append(dict(game=g, shot=sh['id'], t1=q['startFrame'], fs=sh['startFrame'], rec=q['receiverId'], shooter=sh['shooterId'], dfn=c['defPlayerIds'], mus=mus.get(p['chanceId'], [])))
I = pd.DataFrame(items).merge(S[['shot','residuo','dist']], on='shot', how='inner')

pos, ball = {}, {}
for g in GAMES:
    fr_ = set()
    for r in I[I.game==g].itertuples(): fr_.update([r.t1, r.fs])
    a, b = leer(g, fr_)
    pos.update({(g,k):v for k,v in a.items()}); ball.update({(g,k):v for k,v in b.items()})

def asig(mus, defn, fr):
    for m in mus:
        if m['startFrame'] is not None and m['startFrame'] <= fr <= m['endFrame'] and m['defPlayerId'] == defn: return m['offPlayerId']
    return None

out = []
for r in I.itertuples():
    g = r.game
    bt = ball.get((g, r.t1)); P1 = pos.get((g, r.t1), {}); Pf = pos.get((g, r.fs), {})
    if bt is None or r.shooter not in Pf: continue
    sh = Pf[r.shooter]
    aro = np.array([40.75 if sh[0] >= 0 else -40.75, 0.0])
    lado = np.sign(bt[1])
    no_rec = [x for x in r.dfn if asig(r.mus, x, r.t1) != r.rec and x in Pf and x in P1]
    if not no_rec: continue
    xl = min(no_rec, key=lambda x: np.linalg.norm(Pf[x]-aro))
    weak = np.sign(P1[xl][1]) != lado
    m = asig(r.mus, xl, r.t1)
    near_man = bool(m is not None and m in Pf and np.linalg.norm(Pf[xl]-Pf[m]) < 6)
    out.append(dict(game=g, shot=r.shot, last_v1=bool(weak), last_v2=bool(weak and near_man), residuo=r.residuo, dist=r.dist))

L = pd.DataFrame(out)
L.to_csv('/home/claude/ac/last_def.csv', index=False)
print('Tiros con last evaluado:', len(L))
print(f"Regla anterior (solo lado débil): {L.last_v1.mean()*100:.1f} % de tiros")
print(f"Regla nueva (lado débil + a <6 pies de su atacante): {L.last_v2.mean()*100:.1f} % de tiros, n={int(L.last_v2.sum())}")
a = L[L.last_v2].residuo; b = L[~L.last_v2].residuo
print(f"Last nuevo presente: residuo medio {a.mean():+.3f} (n={len(a)}) · ausente: {b.mean():+.3f} (n={len(b)}) · MW p={stats.mannwhitneyu(a,b).pvalue:.4f}")
fit = sm.OLS(L.residuo.astype(float), sm.add_constant(L[['last_v2','dist']].astype(float))).fit(cov_type='cluster', cov_kwds={'groups': L.game.astype(str)})
print(f"Controlando distancia del tiro: {fit.params['last_v2']:+.3f} (p cluster={fit.pvalues['last_v2']:.4f})")
