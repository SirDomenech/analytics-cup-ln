import os, json, glob, gzip, re
import numpy as np, pandas as pd
from scipy import stats
import statsmodels.api as sm
DATA = os.environ.get('SC_DATA', '/mnt/user-data/uploads')
GAMES = ['191313','114086','114099','114169','114234','114243','178442','179612','184439','188630']
def find(g, k): return sorted(glob.glob(os.path.join(DATA, f'{g}_{k}*')))[0]

# 1) Coberturas de screener en los 10 partidos (picks)
cov = []
for g in GAMES:
    ev = json.load(open(find(g, 'dynamic_events')))
    for p in ev['picks']: cov.append(dict(game=g, scr=p['scrDefType'], bhr=p['bhrDefType']))
C = pd.DataFrame(cov)
print('Bloqueos totales:', len(C))
print((C.scr.value_counts(normalize=True)*100).round(1).to_string())
print()
print('Defensa al base (bhr):'); print((C.bhr.value_counts(normalize=True)*100).round(1).to_string())

# 2) Avance del balón durante el show (bloqueo -> primer pase)
def leer(game, frames):
    need = set(frames); out = {}
    path = find(game, 'tracking_data'); op = gzip.open if path.endswith('.gz') else open
    rx = re.compile(r'"frameIdx": (\d+)')
    with op(path, 'rt') as f:
        for line in f:
            m = rx.search(line[:60])
            if m and int(m.group(1)) in need and '"homePlayers": []' not in line[:400]:
                x = json.loads(line); fr = int(m.group(1))
                pl = {q['playerId']: np.array(q['xyz'][:2]) for q in x['homePlayers'] + x['awayPlayers']}
                b = np.array(x['ball']['xyz'][:2]) if x.get('ball') and 'xyz' in x['ball'] else None
                out[fr] = (pl, b)
    return out

rows = []
for g in GAMES:
    ev = json.load(open(find(g, 'dynamic_events')))
    cid_shot = {s['id']: s for s in ev['shots']}
    pas = {}
    for q in ev['passes']:
        if q['startFrame'] is None or q['endFrame'] is None: continue
        pas.setdefault(q['chanceId'], []).append(q)
    for p in ev['picks']:
        if p.get('screenerDefId') is None or p.get('ballhandlerDefId') is None: continue
        f0, bh = p['frame'], p['ballhandlerId']
        pl = sorted([q for q in pas.get(p['chanceId'], []) if q['passerId'] == bh and f0 <= q['startFrame'] <= f0 + 100], key=lambda z: z['startFrame'])
        if not pl: continue
        q = pl[0]
        sh = sorted([s for s in ev['shots'] if s['chanceId'] == p['chanceId'] and s['startFrame'] is not None and s['startFrame'] >= q['startFrame'] and s['shotQuality'] is not None], key=lambda s: s['startFrame'])
        if not sh: continue
        rows.append(dict(game=g, shot=sh[0]['id'], f0=f0, f1=q['endFrame'], fs=sh[0]['startFrame'],
                         shooter=sh[0]['shooterId'], scr=p['scrDefType'], bhr=p['bhrDefType'], bhDef=p['ballhandlerDefId'], bh=bh))
W = pd.DataFrame(rows).drop_duplicates(['game','shot'], keep='first')
print('\nBloqueos con pase y tiro:', len(W))

frames = {}
for g in GAMES:
    fr = set()
    for r in W[W.game == g].itertuples(): fr.update([r.f0, r.f1, r.fs])
    frames.update({(g, k): v for k, v in leer(g, fr).items()})

out = []
for r in W.itertuples():
    A = frames.get((r.game, r.f0)); B = frames.get((r.game, r.f1)); S_ = frames.get((r.game, r.fs))
    if not (A and B and S_) or A[1] is None or B[1] is None: continue
    if r.shooter not in S_[0]: continue
    sign = np.sign(S_[0][r.shooter][0]) or 1.0          # dirección de ataque: aro hacia el que tira
    adv = (B[1][0] - A[1][0]) * sign                    # pies ganados hacia el aro durante el show
    bhd = np.linalg.norm(A[0][r.bhDef] - A[0][r.bh]) if (r.bhDef in A[0] and r.bh in A[0]) else np.nan
    out.append(dict(game=r.game, shot=r.shot, scr=r.scr, bhr=r.bhr, avance=adv, dist_base_pick=bhd))
D = pd.DataFrame(out).dropna(subset=['avance'])
print('Con avance medido:', len(D))
print('Avance medio del balón durante el show: %.2f pies (mediana %.2f)' % (D.avance.mean(), D.avance.median()))
print()
print(D.groupby('scr').avance.agg(['size','mean','median']).round(2).to_string())
print()
print(D.groupby(['scr','bhr']).avance.agg(['size','mean']).round(2).to_string())
print()
D['grupo'] = D.game.astype('category').cat.codes
D['show'] = (D.scr == 'show').astype(int); D['over'] = (D.bhr == 'over').astype(int)
X = sm.add_constant(D[['show','over']].astype(float))
fit = sm.OLS(D.avance, X).fit(cov_type='cluster', cov_kwds={'groups': D.grupo})
print(f'OLS avance ~ show + over: show {fit.params["show"]:+.2f} pies (p={fit.pvalues["show"]:.4f}) · over {fit.params["over"]:+.2f} (p={fit.pvalues["over"]:.4f})')
d2 = D.dropna(subset=['dist_base_pick'])
rho, p = stats.spearmanr(d2.dist_base_pick, d2.avance)
fit2 = sm.OLS(d2.avance, sm.add_constant(d2[['dist_base_pick','show']].astype(float))).fit(cov_type='cluster', cov_kwds={'groups': d2.grupo})
print(f'Distancia del defensor del base al base al bloqueo vs avance: ρ={rho:+.3f} (p={p:.4f}) · controlando show: {fit2.params["dist_base_pick"]:+.2f} pies por pie (p={fit2.pvalues["dist_base_pick"]:.4f}) · n={len(d2)}')
D.to_csv('show_avance_balon.csv', index=False)
