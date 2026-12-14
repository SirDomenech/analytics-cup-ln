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

# ---- residuo (mismo modelo que el cuaderno) ----
rows = []
for g in GAMES:
    ev = json.load(open(find(g, 'dynamic_events')))
    for s in ev['shots']:
        if None in (s['shotQuality'], s['distance'], s['closestDefDist'], s['contestLevel']): continue
        rows.append(dict(shot=s['id'], sq=s['shotQuality'], dist=s['distance'], contest=s['contestLevel'], three=float(bool(s['three'])), cdd=s['closestDefDist']))
S = pd.DataFrame(rows)
X = pd.get_dummies(S[['contest']], drop_first=True).astype(float); X['dist']=S.dist; X['three']=S.three; X['cdd']=S.cdd
mod = LinearRegression().fit(X, S.sq); S['residuo'] = S.sq - mod.predict(X)

# ---- Show + Over, pase del base y tiro ----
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
        if p['scrDefType'] != 'show' or p['bhrDefType'] != 'over': continue
        c = ch.get(p['chanceId'])
        if c is None: continue
        f0, bh = p['frame'], p['ballhandlerId']
        pl = sorted([q for q in pas.get(p['chanceId'], []) if q['passerId'] == bh and f0 <= q['startFrame'] <= f0 + 100], key=lambda z: z['startFrame'])
        if not pl: continue
        q = pl[0]
        sh = sorted([s for s in shots.get(p['chanceId'], []) if s['startFrame'] is not None and s['startFrame'] >= q['startFrame'] and s['shotQuality'] is not None], key=lambda s: s['startFrame'])
        if not sh: continue
        sh = sh[0]
        # defensor del receptor en el inicio del pase
        dR = None
        for m in mus.get(p['chanceId'], []):
            if m['startFrame'] is not None and m['startFrame'] <= q['startFrame'] <= m['endFrame'] and m['offPlayerId'] == q['receiverId']:
                dR = m['defPlayerId']; break
        if dR is None: continue
        items.append(dict(game=g, shot=sh['id'], t1=q['startFrame'], fs=sh['startFrame'], rec=q['receiverId'], defR=dR,
                          dist=sh['distance'], cdd=sh['closestDefDist'], three=float(bool(sh['three']))))
I = pd.DataFrame(items).merge(S[['shot','residuo']], on='shot', how='inner')
print('Show+Over con pase, defensor del receptor identificado y residuo:', len(I))

# ---- posiciones entre el pase y el tiro ----
pos = {}
for g in GAMES:
    sub = I[I.game == g]
    frames = set()
    for r in sub.itertuples(): frames.update(range(r.t1, r.fs + 1))
    pos.update({(g, k): v for k, v in leer(g, frames).items()})

def dist_fr(g, fr, a, b):
    d = pos.get((g, fr), {}); x, y = d.get(a), d.get(b)
    return np.nan if x is None or y is None else float(np.linalg.norm(x - y))

# ---- tiempo de recuperación y ventaja ----
T, C, OPEN, MINDIST = [], [], [], []
for r in I.itertuples():
    ds = [dist_fr(r.game, fr, r.defR, r.rec) for fr in range(r.t1, r.fs + 1)]
    ds = np.array(ds)
    idx = np.where(np.isfinite(ds) & (ds <= 6))[0]
    # tiempo hasta volver a 6 pies del receptor tras el pase; si nunca, censurado al tiro
    if idx.size:
        T.append((idx[0]) / 25.0); C.append(0)
    else:
        T.append((r.fs - r.t1) / 25.0); C.append(1)
    last = ds[-1]
    OPEN.append(float(last > 6) if np.isfinite(last) else np.nan)   # sin ventaja = defensor >6 pies del receptor en el tiro
    MINDIST.append(np.nanmin(ds) if np.any(np.isfinite(ds)) else np.nan)
I['t_rec_s'] = T; I['censurado'] = C; I['abierto_tiro'] = OPEN; I['dist_min_pies'] = MINDIST
I = I.dropna(subset=['residuo', 'abierto_tiro'])
print('Con recuperación medida:', len(I), '| censurados (no recuperó antes del tiro):', int(I.censurado.sum()))

# ---- contrastes ----
def boot_rho(df, x, B=2000):
    games = df.game.unique(); v=[]
    for _ in range(B):
        pick = RNG.choice(games, size=len(games), replace=True)
        sub = pd.concat([df[df.game==g] for g in pick])
        if len(sub) > 10 and sub[x].nunique() > 1: v.append(stats.spearmanr(sub[x], sub.residuo)[0])
    return np.percentile(v, [2.5, 97.5])

print('\n== Tiempo de recuperación (s) ==')
print(I.t_rec_s.describe().round(2).to_string())
rho_t, p_t = stats.spearmanr(I.t_rec_s, I.residuo); lo, hi = boot_rho(I, 't_rec_s')
print(f'Recuperación vs residuo: ρ = {rho_t:+.3f} (p={p_t:.4f}) · IC por partidos [{lo:+.3f}, {hi:+.3f}] · n={len(I)}')

print('\n== Sin ventaja en el tiro (defensor del receptor >6 pies) ==')
a = I[I.abierto_tiro==1].residuo; b = I[I.abierto_tiro==0].residuo
print(f'Abierto: n={len(a)}, media residuo={a.mean():+.3f} · Cubierto: n={len(b)}, media residuo={b.mean():+.3f} · MW p={stats.mannwhitneyu(a,b).pvalue:.4f}')

Xc = sm.add_constant(I[['t_rec_s','dist']].astype(float))
fit = sm.OLS(I.residuo.astype(float), Xc).fit(cov_type='cluster', cov_kwds={'groups': I.game})
print(f'Regresión residuo ~ recuperación + distancia del tiro: pts/s recuperación = {fit.params["t_rec_s"]:+.3f} (p cluster={fit.pvalues["t_rec_s"]:.4f})')

print('\n== Cuartiles de recuperación ==')
I['cuartil'] = pd.qcut(I.t_rec_s.rank(method='first'), 4, labels=['Q1 rápido','Q2','Q3','Q4 lento'])
print(I.groupby('cuartil', observed=True).agg(n=('residuo','size'), residuo_medio=('residuo','mean'), pct_abierto=('abierto_tiro','mean'), dist_tiro=('dist','mean')).round(3).to_string())
I.to_csv('/home/claude/ac/over_recuperacion.csv', index=False)
