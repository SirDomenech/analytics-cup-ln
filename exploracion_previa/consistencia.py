import os, json, glob, gzip, re
import numpy as np, pandas as pd
from scipy import stats
from sklearn.linear_model import LinearRegression
import statsmodels.api as sm
DATA = '/mnt/user-data/uploads'
GAMES = ['191313','114086','114099','114169','114234','114243','178442','179612','184439','188630']
RNG = np.random.default_rng(2026)

def find(game, kind):
    return sorted(glob.glob(os.path.join(DATA, f'{game}_{kind}*')))[0]

def leer(game, frames):
    need = set(frames); out = {}
    path = find(game, 'tracking_data')
    op = gzip.open if path.endswith('.gz') else open
    rx = re.compile(r'"frameIdx": (\d+)')
    with op(path, 'rt') as f:
        for line in f:
            m = rx.search(line[:60])
            if m and int(m.group(1)) in need and '"homePlayers": []' not in line[:400]:
                x = json.loads(line)
                out[int(m.group(1))] = {q['playerId']: np.array(q['xyz'][:2]) for q in x['homePlayers'] + x['awayPlayers']}
    return out

# ---- 1. Bloqueos con show, pase del base y tiro (mismas reglas que el cuaderno) ----
S_all = []
for g in GAMES:
    with open(find(g, 'dynamic_events')) as f: ev = json.load(f)
    ch = {c['id']: c for c in ev['chances']}
    poss = {p['id']: p for p in ev['possessions']}
    pas = {}
    for q in ev['passes']:
        if q['startFrame'] is None or q['endFrame'] is None: continue
        pas.setdefault(q['chanceId'], []).append(q)
    mus = {}
    for m in ev['matchups']: mus.setdefault(m['chanceId'], []).append(m)
    shots = {}
    for s in ev['shots']: shots.setdefault(s['chanceId'], []).append(s)
    for p in ev['picks']:
        if p['scrDefType'] != 'show': continue
        c = ch.get(p['chanceId'])
        if c is None: continue
        f0, bh = p['frame'], p['ballhandlerId']
        pl = sorted([q for q in pas.get(p['chanceId'], []) if q['passerId'] == bh and f0 <= q['startFrame'] <= f0 + 100], key=lambda z: z['startFrame'])
        if not pl: continue
        q = pl[0]
        sh = sorted([s for s in shots.get(p['chanceId'], []) if s['startFrame'] is not None and s['startFrame'] >= f0 and s['shotQuality'] is not None], key=lambda s: s['startFrame'])
        if not sh: continue
        sh = sh[0]
        S_all.append(dict(game=g, chance=p['chanceId'], shot=sh['id'], t1=q['startFrame'], fs=sh['startFrame'],
                          bh=bh, rec=q['receiverId'], scr_def=p['screenerDefId'], dfn=c['defPlayerIds'],
                          mus=mus.get(p['chanceId'], []), dist=sh['distance'], three=float(bool(sh['three'])),
                          cdd=sh['closestDefDist'], sq=sh['shotQuality'], contest=sh['contestLevel']))

# ---- 2. Calidad esperada y residuo (todos los tiros con datos completos) ----
rows = []
for g in GAMES:
    with open(find(g, 'dynamic_events')) as f: ev = json.load(f)
    for s in ev['shots']:
        if None in (s['shotQuality'], s['distance'], s['closestDefDist'], s['contestLevel']): continue
        rows.append(dict(shot=s['id'], sq=s['shotQuality'], dist=s['distance'], contest=s['contestLevel'], three=float(bool(s['three'])), cdd=s['closestDefDist']))
S = pd.DataFrame(rows)
X = pd.get_dummies(S[['contest']], drop_first=True).astype(float)
X['dist'] = S.dist; X['three'] = S.three; X['cdd'] = S.cdd
mod = LinearRegression().fit(X, S.sq)
S['residuo'] = S.sq - mod.predict(X)
print(f'Modelo esperado: {len(S)} tiros, R2 = {mod.score(X, S.sq):.3f}')

B = pd.DataFrame(S_all).merge(S[['shot','residuo']], on='shot', how='inner')
print('Bloqueos show con pase y tiro con residuo:', len(B))

# ---- 3. Posiciones en el inicio del pase y en el tiro ----
pos = {}
for g in GAMES:
    sub = B[B.game == g]
    frames = set(sub.t1) | set(sub.fs)
    pos.update({(g, k): v for k, v in leer(g, frames).items()})

def pt(g, fr, pid):
    d = pos.get((g, fr), {}); return d.get(pid)

def side(v): return np.sign(v) if v is not None and np.isfinite(v) else np.nan

# ---- 4. Cuatro definiciones fijadas de antes: lado del pase respecto a la ayuda ----
# Ayuda = defensor no asignado al receptor en el inicio del pase; el más cercano al base.
D = {'D1':[], 'D2':[], 'D3':[], 'D4':[]}
for r in B.itertuples():
    g = r.game
    bh = pt(g, r.t1, r.bh); rec = pt(g, r.t1, r.rec); recf = pt(g, r.fs, r.rec)
    if bh is None or rec is None:
        for k in D: D[k].append(np.nan)
        continue
    # defensores no asignados al receptor en t1
    def asig(defn, fr):
        for m in r.mus:
            if m['startFrame'] is not None and m['startFrame'] <= fr <= m['endFrame'] and m['defPlayerId'] == defn:
                return m['offPlayerId']
        return None
    no_rec = [x for x in r.dfn if asig(x, r.t1) != r.rec]
    dpos = [(x, pt(g, r.t1, x)) for x in no_rec]; dpos = [(x, v) for x, v in dpos if v is not None]
    if dpos:
        xH, vH = min(dpos, key=lambda z: np.linalg.norm(z[1] - bh))
    else:
        xH, vH = None, None
    dy_pase = np.sign(rec[1] - bh[1])
    # D1: lado relativo al base
    D['D1'].append(float(dy_pase == np.sign(vH[1] - bh[1])) if vH is not None and dy_pase != 0 else np.nan)
    # D2: lado relativo a la línea central (y = 0)
    D['D2'].append(float(np.sign(rec[1]) == np.sign(vH[1])) if vH is not None and rec[1] != 0 else np.nan)
    # D3: ayuda = defensor no asignado más cercano al receptor en el tiro; ¿queda más allá del receptor en el sentido del pase?
    dpos3 = [(x, pt(g, r.fs, x)) for x in no_rec]; dpos3 = [(x, v) for x, v in dpos3 if v is not None and recf is not None]
    if dpos3 and recf is not None and dy_pase != 0:
        _, v3 = min(dpos3, key=lambda z: np.linalg.norm(z[1] - recf))
        D['D3'].append(float(np.sign(v3[1] - recf[1]) == dy_pase))
    else:
        D['D3'].append(np.nan)
    # D4: lado del defensor del bloqueador (screenerDefId) respecto al base
    vs = pt(g, r.t1, r.scr_def)
    D['D4'].append(float(dy_pase == np.sign(vs[1] - bh[1])) if vs is not None and dy_pase != 0 else np.nan)

for k in D: B[k] = D[k]

# ---- 5. Contraste: lado del pase vs residuo, controlando por distancia del tiro ----
def contraste(col, df):
    d = df[[col, 'residuo', 'dist', 'game']].dropna()
    if len(d) < 30 or d[col].nunique() < 2: return None
    a = d[d[col] == 1].residuo; b = d[d[col] == 0].residuo
    mw_p = stats.mannwhitneyu(a, b).pvalue
    Xr = sm.add_constant(d[[col, 'dist']].astype(float))
    fit = sm.OLS(d.residuo.astype(float), Xr).fit(cov_type='cluster', cov_kwds={'groups': d.game})
    coef = fit.params[col]
    games = d.game.unique(); boots = []
    for _ in range(2000):
        pick = RNG.choice(games, size=len(games), replace=True)
        sub = pd.concat([d[d.game == gg] for gg in pick])
        if sub[col].nunique() < 2: continue
        Xs = sm.add_constant(sub[[col, 'dist']].astype(float))
        boots.append(sm.OLS(sub.residuo.astype(float), Xs).fit().params[col])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return dict(n=len(d), pct_lado1=round(100*len(a)/len(d),1), media_lado1=round(a.mean(),3), media_lado0=round(b.mean(),3),
                MW_p=round(mw_p,4), coef_ctrl_dist=round(coef,3), p_cluster=round(fit.pvalues[col],4),
                IC_partidos=(round(lo,3), round(hi,3)), rho=round(stats.spearmanr(d[col], d.residuo)[0],3))

tabla = []
for k, lab in [('D1','Base vs ayuda más cercana al base'),('D2','Línea central y=0'),('D3','Ayuda más cercana al receptor (en el tiro)'),('D4','Defensor del bloqueador')]:
    res = contraste(k, B)
    if res: tabla.append(dict(definicion=k, descripcion=lab, **res))
T = pd.DataFrame(tabla)
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30)
print(T.to_string(index=False))
T.to_csv('/home/claude/ac/consistencia_lado_pase.csv', index=False)
B.to_pickle('/home/claude/ac/consistencia.pkl')
