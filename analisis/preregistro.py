import json, numpy as np, pandas as pd, statsmodels.api as sm
from scipy import stats
import os
src = open('/home/claude/ac2/exec_base.py').read().split("print('BP columns")[0]
src = src.replace("        if 'ventaja_rebote' in src and 'def ventaja_rebote' in src:\n            break\n", "")
nb = json.load(open('/home/claude/entrega/executed_roles.ipynb'))
ns = {}
for c in nb['cells']:
    if c['cell_type'] != 'code': continue
    code = ''.join(c['source'])
    if code.startswith('import') or 'print(' in code and 'def ' not in code and 'S = pd.DataFrame' not in code and 'ventaja' not in code and 'BP' not in code:
        pass
    if 'ventaja_rebote(g, fr, shooter, R)' in code or 'def ventaja_rebote' in code:
        exec(compile(code, 'cell', 'exec'), ns); break
    exec(compile(code, 'cell', 'exec'), ns)
S, BP = ns['S'], ns['BP']
pos_de, asignado, cargar_eventos, GAMES = ns['pos_de'], ns['asignado'], ns['cargar_eventos'], ns['GAMES']
rng = np.random.default_rng(2026)

# --- datos de evento: pick frame, distancia del pase y nº de pases por tiro
pick_frame, pass_info = {}, {}
for g in GAMES:
    ev = cargar_eventos(g)
    cid_of = {s['id']: s['chanceId'] for s in ev['shots']}
    pf = {p['chanceId']: p['frame'] for p in ev['picks']}
    chance_passes = {}
    for q in ev['passes']:
        if q['startFrame'] is None: continue
        chance_passes.setdefault(q['chanceId'], []).append(q)
    for sid, cid in cid_of.items():
        pick_frame[(g, sid)] = pf.get(cid)
        pass_info[(g, sid)] = chance_passes.get(cid, [])

B = BP.drop_duplicates(['game','shot'], keep='first').copy()
B = B.merge(S[['game','shot','residuo','dist','def_reb','ventaja_10']], on=['game','shot'], how='left')
B = B.dropna(subset=['residuo','dist'])

def ols(df, y, xs):
    d = df.dropna(subset=[y]+xs).copy(); d['g'] = d.game.astype('category').cat.codes
    X = sm.add_constant(d[xs].astype(float))
    return sm.OLS(d[y].astype(float), X).fit(cov_type='cluster', cov_kwds={'groups': d.g}), len(d)

def boot(df, x, B_=2000):
    games = df.game.unique(); v = []
    for _ in range(B_):
        pick = rng.choice(games, size=len(games), replace=True)
        sub = pd.concat([df[df.game == gg] for gg in pick])
        if len(sub) > 10 and sub[x].nunique() > 1: v.append(stats.spearmanr(sub[x], sub.residuo)[0])
    return np.percentile(v, [2.5, 97.5])

def reporta(nombre, df, x):
    d = df.dropna(subset=[x, 'residuo', 'dist'])
    rho, p = stats.spearmanr(d[x], d.residuo); lo, hi = boot(d, x)
    fit, n = ols(d, 'residuo', [x, 'dist'])
    print(f'{nombre}: n={n} · ρ={rho:+.3f} (p={p:.4f}) IC partidos [{lo:+.3f};{hi:+.3f}] · '
          f'controlando distancia: {fit.params[x]:+.3f} pts por unidad (p={fit.pvalues[x]:.4f})')
    return d

# H1 tiempo de circulación (s desde el bloqueo hasta el primer pase)
B['t_circ'] = [ (r.t1 - pick_frame[(r.game, r.shot)]) / 25.0 if pick_frame.get((r.game, r.shot)) is not None else np.nan for r in B.itertuples()]
# H2 distancia del primer pase
def first_pass(g, sid, t1):
    for q in pass_info.get((g, sid), []):
        if q['startFrame'] == t1: return q
    return None
B['d_pase'] = [ (lambda q: q['distance'] if q and q['distance'] is not None else np.nan)(first_pass(r.game, r.shot, r.t1)) for r in B.itertuples()]
# H3 pases entre el bloqueo y el tiro
B['n_pases'] = [ sum(1 for q in pass_info.get((r.game, r.shot), []) if pick_frame.get((r.game, r.shot)) is not None and pick_frame[(r.game, r.shot)] <= q['startFrame'] <= r.fs) for r in B.itertuples()]

# H4 número de ayudas al receptor (no asignados al receptor a <6 pies entre el pase y el tiro)
def n_ayudas(r):
    P1, _ = pos_de(r.game, r.t1)
    if r.rec not in P1: return np.nan
    no_rec = [x for x in r.dfn if x in P1 and asignado(r.mus, x, r.t1) != r.rec]
    cont = 0
    for x in no_rec:
        for fr in range(r.t1, r.fs + 1):
            P = pos_de(r.game, fr)[0]
            a, b = P.get(x), P.get(r.rec)
            if a is not None and b is not None and np.linalg.norm(a - b) < 6:
                cont += 1; break
    return cont
B['n_ayudas'] = [n_ayudas(r) for r in B.itertuples()]

print(f'Tiros con pase únicos y residuo: {len(B)}')
print(f'Cobertura: t_circ {B.t_circ.notna().sum()}, d_pase {B.d_pase.notna().sum()}, n_ayudas {B.n_ayudas.notna().sum()}')
print('Descriptivos: t_circ mediana %.2f s | d_pase mediana %.1f pies | n_pases media %.2f | n_ayudas media %.2f' % (
    B.t_circ.median(), B.d_pase.median(), B.n_pases.mean(), B.n_ayudas.mean()))
print()
reporta('H1 tiempo de circulación (s)', B, 't_circ')
reporta('H2 distancia del pase (pies)', B, 'd_pase')
reporta('H3 pases antes del tiro', B, 'n_pases')
reporta('H4 nº de ayudas al receptor', B, 'n_ayudas')

# H5 rebote: interacción ventaja × distancia (logit)
R = S.dropna(subset=['def_reb','ventaja_10','dist']).copy()
R['g'] = R.game.astype('category').cat.codes
R['dc'] = (R.dist - R.dist.mean()) / R.dist.std()
R['inter'] = R.ventaja_10 * R.dc
lg = sm.Logit(R.def_reb.astype(float), sm.add_constant(R[['ventaja_10','dc','inter']].astype(float))).fit(disp=0, cov_type='cluster', cov_kwds={'groups': R.g})
print(f'\nH5 rebote (n={int(lg.nobs)}): OR ventaja={np.exp(lg.params["ventaja_10"]):.2f} (p={lg.pvalues["ventaja_10"]:.4f}) · '
      f'OR interacción ventaja×distancia (por DE)={np.exp(lg.params["inter"]):.2f} [IC {np.exp(lg.conf_int().loc["inter",0]):.2f}; {np.exp(lg.conf_int().loc["inter",1]):.2f}] (p={lg.pvalues["inter"]:.4f})')
R['tercil'] = pd.qcut(R.dist, 3, labels=['corto','medio','largo'])
for t in ['corto','medio','largo']:
    d = R[R.tercil == t]
    lt = sm.Logit(d.def_reb.astype(float), sm.add_constant(d[['ventaja_10']].astype(float))).fit(disp=0)
    print(f'  tiros {t} (n={len(d)}, dist media {d.dist.mean():.1f} pies): OR ventaja={np.exp(lt.params["ventaja_10"]):.2f} (p={lt.pvalues["ventaja_10"]:.4f})')

B.to_csv('preregistro_datos.csv', index=False)
