import os, json, glob, gzip, re
import numpy as np, pandas as pd
from scipy import stats
import statsmodels.api as sm
from sklearn.linear_model import LinearRegression
DATA = os.environ.get('SC_DATA', '/mnt/user-data/uploads')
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
                pl = {q['playerId']: np.array(q['xyz'][:2]) for q in x['homePlayers'] + x['awayPlayers']}
                b = np.array(x['ball']['xyz'][:2]) if x.get('ball') and 'xyz' in x['ball'] else None
                out[int(m.group(1))] = (pl, b)
    return out

# residuo (mismo modelo del cuaderno)
rows = []
for g in GAMES:
    ev = json.load(open(find(g, 'dynamic_events')))
    for s in ev['shots']:
        if None in (s['shotQuality'], s['distance'], s['closestDefDist'], s['contestLevel']): continue
        rows.append(dict(game=g, shot=s['id'], sq=s['shotQuality'], dist=s['distance'], contest=s['contestLevel'], three=float(bool(s['three'])), cdd=s['closestDefDist']))
S = pd.DataFrame(rows)
X = pd.get_dummies(S[['contest']], drop_first=True).astype(float); X['dist']=S.dist; X['three']=S.three; X['cdd']=S.cdd
S['residuo'] = S.sq - LinearRegression().fit(X, S.sq).predict(X)

# Show + Over, con pase
items = []
for g in GAMES:
    ev = json.load(open(find(g, 'dynamic_events')))
    pas = {}
    for q in ev['passes']:
        if q['startFrame'] is None or q['endFrame'] is None: continue
        pas.setdefault(q['chanceId'], []).append(q)
    shots = {}
    for s in ev['shots']: shots.setdefault(s['chanceId'], []).append(s)
    for p in ev['picks']:
        if p['scrDefType'] != 'show' or p['bhrDefType'] != 'over': continue
        if p['screenerDefId'] is None or p['screenerId'] is None or p.get('ballhandlerDefId') is None: continue
        f0, bh = p['frame'], p['ballhandlerId']
        pl = sorted([q for q in pas.get(p['chanceId'], []) if q['passerId'] == bh and f0 <= q['startFrame'] <= f0 + 100], key=lambda z: z['startFrame'])
        if not pl: continue
        q = pl[0]
        sh = sorted([s for s in shots.get(p['chanceId'], []) if s['startFrame'] is not None and s['startFrame'] >= q['startFrame'] and s['shotQuality'] is not None], key=lambda s: s['startFrame'])
        if not sh: continue
        sh = sh[0]
        items.append(dict(game=g, shot=sh['id'], t1=q['startFrame'], fs=sh['startFrame'], scr=p['screenerId'], scrDef=p['screenerDefId'],
                          bh=bh, bhDef=p['ballhandlerDefId']))
I = pd.DataFrame(items).merge(S[['game','shot','residuo','dist']], on=['game','shot'], how='inner')
print('Show+Over con pase, residuo y defensores identificados:', len(I))

pos = {}
for g in GAMES:
    frames = set()
    for r in I[I.game == g].itertuples(): frames.update(range(r.t1, r.fs + 1))
    pos.update({(g, k): v for k, v in leer(g, frames).items()})

def d(g, fr, a, b):
    P = pos.get((g, fr), ({}, None))[0]; x, y = P.get(a), P.get(b)
    return np.nan if x is None or y is None else float(np.linalg.norm(x - y))

rec_t, cens, abierto, d0, lado_bl, dist_base = [], [], [], [], [], []
for r in I.itertuples():
    ds = np.array([d(r.game, fr, r.scrDef, r.scr) for fr in range(r.t1, r.fs + 1)])
    d0.append(ds[0] if np.isfinite(ds[0]) else np.nan)
    idx = np.where(np.isfinite(ds) & (ds <= 6))[0]
    if idx.size: rec_t.append(idx[0] / 25.0); cens.append(0)
    else: rec_t.append((r.fs - r.t1) / 25.0); cens.append(1)
    last = ds[-1]
    abierto.append(float(last > 6) if np.isfinite(last) else np.nan)
    # lado del bloqueador respecto al balón en t1 (mismo criterio que lado fuerte/débil)
    P1, bt = pos.get((r.game, r.t1), ({}, None))
    y_def = P1.get(r.scrDef)
    lado_bl.append(('fuerte' if np.sign(y_def[1]) == np.sign(bt[1]) else 'debil') if (y_def is not None and bt is not None) else None)
    # distancia del defensor del base al base en t1
    dist_base.append(d(r.game, r.t1, r.bhDef, r.bh))

I['t_rec_s'] = rec_t; I['censurado'] = cens; I['abierto_tiro'] = abierto
I['d_bloq_t1'] = d0; I['lado_bloq'] = lado_bl; I['dist_base_t1'] = dist_base
print('Distancia del bloqueador a su atacante en t1 (pies, mediana):', round(I.d_bloq_t1.median(),2))

# --- Oportunidad 1: bloqueador, lado fuerte/débil, excluyendo los ya cerca al empezar el pase
B = I.dropna(subset=['t_rec_s','residuo','lado_bloq','d_bloq_t1']).copy()
print('\n[1] Bloqueador: total con medida', len(B))
B = B[B.d_bloq_t1 > 6]
print('[1] Excluidos los ya a <=6 pies en t1. Quedan:', len(B), '| censurados (no recuperó):', int(B.censurado.sum()))
def boot(df, x, B_=2000):
    games = df.game.unique(); v = []
    for _ in range(B_):
        pick = RNG.choice(games, size=len(games), replace=True)
        sub = pd.concat([df[df.game == g] for g in pick])
        if len(sub) > 10 and sub[x].nunique() > 1: v.append(stats.spearmanr(sub[x], sub.residuo)[0])
    return np.percentile(v, [2.5, 97.5])
for lado in ['fuerte','debil']:
    d1 = B[B.lado_bloq == lado]
    if len(d1) < 15: print(f'  lado {lado}: n={len(d1)} (muy pocos)'); continue
    rho, p = stats.spearmanr(d1.t_rec_s, d1.residuo); lo, hi = boot(d1, 't_rec_s')
    fit = sm.OLS(d1.residuo.astype(float), sm.add_constant(d1[['t_rec_s','dist']].astype(float))).fit(cov_type='cluster', cov_kwds={'groups': d1.game})
    print(f'  lado {lado}: n={len(d1)} · ρ={rho:+.3f} (p={p:.4f}) IC partidos [{lo:+.3f};{hi:+.3f}] · controlando distancia {fit.params["t_rec_s"]:+.2f} pts/s (p={fit.pvalues["t_rec_s"]:.4f})')
rho, p = stats.spearmanr(B.t_rec_s, B.residuo)
print(f'  todos (sin separar): n={len(B)} · ρ={rho:+.3f} (p={p:.4f})')

# --- Oportunidad 2: distancia del defensor del base al base en el pase
C2 = I.dropna(subset=['dist_base_t1','residuo']).copy()
print('\n[2] Base: n con distancia', len(C2), '| mediana distancia (pies)', round(C2.dist_base_t1.median(),2))
rho, p = stats.spearmanr(C2.dist_base_t1, C2.residuo); lo, hi = boot(C2, 'dist_base_t1')
fit = sm.OLS(C2.residuo.astype(float), sm.add_constant(C2[['dist_base_t1','dist']].astype(float))).fit(cov_type='cluster', cov_kwds={'groups': C2.game})
print(f'  ρ distancia base vs residuo={rho:+.3f} (p={p:.4f}) IC partidos [{lo:+.3f};{hi:+.3f}] · controlando distancia tiro {fit.params["dist_base_t1"]:+.2f} pts/pie (p={fit.pvalues["dist_base_t1"]:.4f})')
C2['cuartil'] = pd.qcut(C2.dist_base_t1.rank(method='first'), 4, labels=['Q1 cerca','Q2','Q3','Q4 lejos'])
print(C2.groupby('cuartil', observed=True).agg(n=('residuo','size'), residuo_medio=('residuo','mean'), dist_media=('dist_base_t1','mean')).round(2).to_string())

I.to_csv('oportunidades_show_over.csv', index=False)
