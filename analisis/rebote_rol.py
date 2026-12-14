import numpy as np, pandas as pd, statsmodels.api as sm
from scipy import stats
exec(open('exec_base.py').read().split("print('BP columns")[0])
BP, S = ns['BP'], ns['S']
pos_de, asignado, aro_de, cargar_eventos = ns['pos_de'], ns['asignado'], ns['aro_de'], ns['cargar_eventos']
GAMES = ns['GAMES']

# defensor del bloqueador (screenerDefId) por tiro
scr_def = {}
for g in GAMES:
    ev = cargar_eventos(g)
    ch_of_shot = {s['id']: s['chanceId'] for s in ev['shots']}
    scr_of_chance = {p['chanceId']: p.get('screenerDefId') for p in ev['picks']}
    for sid, cid in ch_of_shot.items():
        scr_def[(g, sid)] = scr_of_chance.get(cid)

reb = S[['game','shot','def_reb']]
rows = []
for r in BP.itertuples():
    P, bt = pos_de(r.game, r.fs)
    if r.shooter not in P: continue
    dfn = set(r.dfn)
    rim = aro_de(P[r.shooter])
    sd = scr_def.get((r.game, r.shot))
    of_near = 0
    for k, p in P.items():
        if k in dfn or k == r.shooter: continue
        if np.linalg.norm(p - rim) <= 10: of_near += 1
    feat = dict(game=r.game, shot=r.shot, scr=r.scr)
    near = {'tir': 0, 'rec': 0, 'scr': 0}; n_otro = 0; n_def = 0
    for x in dfn:
        if x not in P: continue
        if np.linalg.norm(P[x] - rim) > 10: continue
        n_def += 1
        a = asignado(r.mus, x, r.fs)
        if a == r.shooter: near['tir'] += 1
        elif a == r.rec: near['rec'] += 1
        elif x == sd: near['scr'] += 1
        else: n_otro += 1
    feat.update(near_tir=near['tir'], near_rec=near['rec'], near_scr=near['scr'],
                n_otro=n_otro, n_of=of_near, ventaja_chk=n_def - of_near)
    rows.append(feat)

F = pd.DataFrame(rows).drop_duplicates(['game','shot'], keep='first').merge(reb, on=['game','shot'], how='left')
print('Filas BP:', len(rows), '| tiros únicos:', len(F))
F = F.merge(S[['game','shot','dist']], on=['game','shot'], how='left')
# comprobación: debe coincidir con ventaja_10 del cuaderno
print('Ventaja media (defensores - atacantes a 10 pies):', round(F.ventaja_chk.mean(),2), '| distribución:', F.ventaja_chk.value_counts().sort_index().to_dict())
R = F.dropna(subset=['def_reb','dist']).copy()
R['show'] = (R.scr == 'show').astype(int)
R['grupo'] = R.game.astype('category').cat.codes
print(f'Tiros con pase y rebote registrado: {len(R)} · rebote defensivo {R.def_reb.mean()*100:.1f} %')
print()
for v in ['near_tir','near_rec','near_scr']:
    g1 = R[R[v]>0].def_reb; g0 = R[R[v]==0].def_reb
    print(f'{v}: presente n={len(g1)} reb {g1.mean()*100:.1f}% · ausente n={len(g0)} reb {g0.mean()*100:.1f}%')
print()
X = ['near_tir','near_rec','near_scr','n_otro','n_of','dist','show']
lg = sm.Logit(R.def_reb.astype(float), sm.add_constant(R[X].astype(float))).fit(disp=0, cov_type='cluster', cov_kwds={'groups': R.grupo})
for v in X:
    print(f'{v:10s} OR={np.exp(lg.params[v]):.2f}  IC95 [{np.exp(lg.conf_int().loc[v,0]):.2f}; {np.exp(lg.conf_int().loc[v,1]):.2f}]  p={lg.pvalues[v]:.4f}')
print('n modelo', int(lg.nobs))
R.to_csv('rebote_por_rol.csv', index=False)
