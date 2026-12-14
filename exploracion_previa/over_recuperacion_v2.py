import os, json, glob, gzip, re
import numpy as np, pandas as pd
from scipy import stats
from sklearn.linear_model import LinearRegression
import statsmodels.api as sm
DATA = '/mnt/user-data/uploads'
GAMES = ['191313','114086','114099','114169','114234','114243','178442','179612','184439','188630']
RNG = np.random.default_rng(2026)
def find(g, k): return sorted(glob.glob(os.path.join(DATA, f'{g}_{k}*')))[0]
def leer(game, frames):
    need = set(frames); out = {}
    path = find(game, 'tracking_data'); op = gzip.open if path.endswith('.gz') else open
    rx = re.compile(r'"frameIdx": (\d+)')
    with op(path, 'rt') as f:
        for line in f:
            m = rx.search(line[:60])
            if m and int(m.group(1)) in need and '"homePlayers": []' not in line[:400]:
                x = json.loads(line)
                out[int(m.group(1))] = {q['playerId']: np.array(q['xyz'][:2]) for q in x['homePlayers'] + x['awayPlayers']}
    return out

# residuo (mismo modelo del cuaderno)
rows = []
for g in GAMES:
    ev = json.load(open(find(g, 'dynamic_events')))
    for s in ev['shots']:
        if None in (s['shotQuality'], s['distance'], s['closestDefDist'], s['contestLevel']): continue
        rows.append(dict(shot=s['id'], sq=s['shotQuality'], dist=s['distance'], contest=s['contestLevel'], three=float(bool(s['three'])), cdd=s['closestDefDist']))
S = pd.DataFrame(rows)
X = pd.get_dummies(S[['contest']], drop_first=True).astype(float); X['dist']=S.dist; X['three']=S.three; X['cdd']=S.cdd
mod = LinearRegression().fit(X, S.sq); S['residuo'] = S.sq - mod.predict(X)

# Show + Over, con pase, tiro y defensor del bloqueador identificado
items = []
for g in GAMES:
    ev = json.load(open(find(g, 'dynamic_events')))
    ch = {c['id']: c for c in ev['chances']}
    pas = {}
    for q in ev['passes']:
        if q['startFrame'] is None or q['endFrame'] is None: continue
        pas.setdefault(q['chanceId'], []).append(q)
    shots = {}
    for s in ev['shots']: shots.setdefault(s['chanceId'], []).append(s)
    for p in ev['picks']:
        if p['scrDefType'] != 'show' or p['bhrDefType'] != 'over': continue
        if p['screenerDefId'] is None or p['screenerId'] is None: continue
        f0, bh = p['frame'], p['ballhandlerId']
        pl = sorted([q for q in pas.get(p['chanceId'], []) if q['passerId'] == bh and f0 <= q['startFrame'] <= f0 + 100], key=lambda z: z['startFrame'])
        if not pl: continue
        q = pl[0]
        sh = sorted([s for s in shots.get(p['chanceId'], []) if s['startFrame'] is not None and s['startFrame'] >= q['startFrame'] and s['shotQuality'] is not None], key=lambda s: s['startFrame'])
        if not sh: continue
        sh = sh[0]
        items.append(dict(game=g, shot=sh['id'], t1=q['startFrame'], fs=sh['startFrame'], scr=p['screenerId'], scrDef=p['screenerDefId'],
                          dist=sh['distance'], cdd=sh['closestDefDist']))
I = pd.DataFrame(items).merge(S[['shot','residuo']], on='shot', how='inner')
print('Show+Over con pase, defensor del bloqueador y residuo:', len(I))

pos = {}
for g in GAMES:
    frames = set()
    for r in I[I.game == g].itertuples(): frames.update(range(r.t1, r.fs + 1))
    pos.update({(g, k): v for k, v in leer(g, frames).items()})

def dfr(g, fr, a, b):
    d = pos.get((g, fr), {}); x, y = d.get(a), d.get(b)
    return np.nan if x is None or y is None else float(np.linalg.norm(x - y))

T, C, OPEN = [], [], []
for r in I.itertuples():
    ds = np.array([dfr(r.game, fr, r.scrDef, r.scr) for fr in range(r.t1, r.fs + 1)])
    idx = np.where(np.isfinite(ds) & (ds <= 6))[0]
    if idx.size: T.append(idx[0] / 25.0); C.append(0)
    else: T.append((r.fs - r.t1) / 25.0); C.append(1)
    last = ds[-1] if np.isfinite(ds[-1]) else np.nan
    OPEN.append(float(last > 6) if np.isfinite(last) else np.nan)
I['t_rec_s'] = T; I['censurado'] = C; I['abierto_tiro'] = OPEN
I = I.dropna(subset=['residuo', 'abierto_tiro'])
print('Con medida completa:', len(I), '| censurados:', int(I.censurado.sum()))
print(I.t_rec_s.describe().round(2).to_string())

def boot(df, x, B=2000):
    games = df.game.unique(); v = []
    for _ in range(B):
        pick = RNG.choice(games, size=len(games), replace=True)
        sub = pd.concat([df[df.game == g] for g in pick])
        if len(sub) > 10 and sub[x].nunique() > 1: v.append(stats.spearmanr(sub[x], sub.residuo)[0])
    return np.percentile(v, [2.5, 97.5])

rho, p = stats.spearmanr(I.t_rec_s, I.residuo); lo, hi = boot(I, 't_rec_s')
print(f'\nRecuperación del defensor del bloqueador vs residuo: ρ = {rho:+.3f} (p={p:.4f}) · IC partidos [{lo:+.3f}, {hi:+.3f}] · n={len(I)}')
a = I[I.abierto_tiro==1].residuo; b = I[I.abierto_tiro==0].residuo
print(f'Bloqueador abierto en el tiro (>6 pies): n={len(a)}, residuo medio={a.mean():+.3f} · cubierto: n={len(b)}, {b.mean():+.3f} · MW p={stats.mannwhitneyu(a,b).pvalue:.4f}')
fit = sm.OLS(I.residuo.astype(float), sm.add_constant(I[['t_rec_s','dist']].astype(float))).fit(cov_type='cluster', cov_kwds={'groups': I.game})
print(f'Regresión (distancia del tiro controlada): pts/s = {fit.params["t_rec_s"]:+.3f} (p cluster={fit.pvalues["t_rec_s"]:.4f})')
I['cuartil'] = pd.qcut(I.t_rec_s.rank(method='first'), 4, labels=['Q1 rápido','Q2','Q3','Q4 lento'])
print(I.groupby('cuartil', observed=True).agg(n=('residuo','size'), residuo_medio=('residuo','mean'), pct_abierto=('abierto_tiro','mean'), dist_tiro=('dist','mean')).round(3).to_string())
I.to_csv('/home/claude/ac/over_recuperacion_v2.csv', index=False)
