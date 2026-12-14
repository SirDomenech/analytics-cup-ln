import os, json, glob, gzip, re
import numpy as np, pandas as pd
from scipy import stats
import statsmodels.api as sm
DATA = os.environ.get('SC_DATA', '/mnt/user-data/uploads')
GAMES = ['191313','114086','114099','114169','114234','114243','178442','179612','184439','188630']
def find(g, k): return sorted(glob.glob(os.path.join(DATA, f'{g}_{k}*')))[0]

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

# residuo por tiro
rows = []
for g in GAMES:
    ev = json.load(open(find(g, 'dynamic_events')))
    for s in ev['shots']:
        if None in (s['shotQuality'], s['distance'], s['closestDefDist'], s['contestLevel']): continue
        rows.append(dict(game=g, shot=s['id'], sq=s['shotQuality'], dist=s['distance'], contest=s['contestLevel'], three=float(bool(s['three'])), cdd=s['closestDefDist']))
S = pd.DataFrame(rows)
from sklearn.linear_model import LinearRegression
X = pd.get_dummies(S[['contest']], drop_first=True).astype(float); X['dist']=S.dist; X['three']=S.three; X['cdd']=S.cdd
S['residuo'] = S.sq - LinearRegression().fit(X, S.sq).predict(X)

# bloqueos: show (over) y soft, con pase y tiro
W = []
for g in GAMES:
    ev = json.load(open(find(g, 'dynamic_events')))
    pas = {}
    for q in ev['passes']:
        if q['startFrame'] is None or q['endFrame'] is None: continue
        pas.setdefault(q['chanceId'], []).append(q)
    for p in ev['picks']:
        if p['scrDefType'] not in ('show','soft'): continue
        if p.get('ballhandlerDefId') is None: continue
        f0, bh = p['frame'], p['ballhandlerId']
        pl = sorted([q for q in pas.get(p['chanceId'], []) if q['passerId'] == bh and f0 <= q['startFrame'] <= f0 + 100], key=lambda z: z['startFrame'])
        if not pl: continue
        q = pl[0]
        sh = sorted([s for s in ev['shots'] if s['chanceId'] == p['chanceId'] and s['startFrame'] is not None and s['startFrame'] >= q['startFrame'] and s['shotQuality'] is not None], key=lambda s: s['startFrame'])
        if not sh: continue
        W.append(dict(game=g, shot=sh[0]['id'], f0=f0, f1=q['endFrame'], fs=sh[0]['startFrame'], shooter=sh[0]['shooterId'],
                      scr=p['scrDefType'], bhr=p['bhrDefType'], bh=bh, bhDef=p['ballhandlerDefId'], dist_pase=q['distance']))
W = pd.DataFrame(W).drop_duplicates(['game','shot'], keep='first')

frames = {}
for g in GAMES:
    fr = set()
    for r in W[W.game == g].itertuples(): fr.update(range(r.f0, r.f0 + 26)); fr.update([r.f1, r.fs])
    frames.update({(g, k): v for k, v in leer(g, fr).items()})

out = []
for r in W.itertuples():
    S_ = frames.get((r.game, r.fs))
    if not S_ or r.shooter not in S_[0]: continue
    sign = np.sign(S_[0][r.shooter][0]) or 1.0
    A = frames.get((r.game, r.f0)); B = frames.get((r.game, r.f1))
    if not A or not B or A[1] is None or B[1] is None: continue
    adv = (B[1][0] - A[1][0]) * sign
    # criterio 1: defensor del base a <=6 pies del base en el primer segundo
    llega = False
    for fr in range(r.f0, r.f0 + 26):
        F = frames.get((r.game, fr))
        if F and r.bhDef in F[0] and r.bh in F[0] and np.linalg.norm(F[0][r.bhDef] - F[0][r.bh]) <= 6:
            llega = True; break
    out.append(dict(game=r.game, shot=r.shot, scr=r.scr, bhr=r.bhr, avance=adv, llega=llega, dist_pase=r.dist_pase))
D = pd.DataFrame(out).merge(S[['game','shot','residuo','dist']], on=['game','shot'], how='inner')
D['bien'] = np.where(D.scr == 'show', np.where(D.llega & (D.avance <= 5), 'show_bien', 'show_mal'), 'soft')
D['crit3'] = D.dist_pase <= 20
print('Bloqueos con pase, tiro y residuo:', len(D))
print(D.groupby('bien').agg(n=('avance','size'), avance_media=('avance','mean'), avance_med=('avance','median'),
      residuo_media=('residuo','mean'), residuo_med=('residuo','median'), crit3_pct=('crit3','mean')).round(2).to_string())
print()
sb, sm_ = D[D.bien=='show_bien'], D[D.bien=='show_mal']
print('Show bien con over/under:', sb.bhr.value_counts().to_dict(), '| show mal:', sm_.bhr.value_counts().to_dict())
print()
# H1: avance bien < mal
print('H1 avance bien vs mal (Mann-Whitney p=%.4f)' % stats.mannwhitneyu(sb.avance, sm_.avance).pvalue)
# H2: residuo bien < mal (controlando distancia)
D['g'] = D.game.astype('category').cat.codes
d2 = D[D.bien.isin(['show_bien','show_mal'])].copy(); d2['bien01'] = (d2.bien=='show_bien').astype(float)
fit = sm.OLS(d2.residuo.astype(float), sm.add_constant(d2[['bien01','dist']].astype(float))).fit(cov_type='cluster', cov_kwds={'groups': d2.g.astype('category').cat.codes})
print(f'H2 residuo: bien vs mal = {fit.params["bien01"]:+.2f} pts (p={fit.pvalues["bien01"]:.4f}) · MW p={stats.mannwhitneyu(sb.residuo, sm_.residuo).pvalue:.4f}')
# H3: residuo bien vs soft
d3 = D[D.bien.isin(['show_bien','soft'])].copy(); d3['bien01'] = (d3.bien=='show_bien').astype(float)
fit3 = sm.OLS(d3.residuo.astype(float), sm.add_constant(d3[['bien01','dist']].astype(float))).fit(cov_type='cluster', cov_kwds={'groups': d3.g})
print(f'H3 residuo: bien vs soft = {fit3.params["bien01"]:+.2f} pts (p={fit3.pvalues["bien01"]:.4f})')
print()
print('Sensibilidad: show bien con criterio 3 (pase <=20 pies):', int(sb.crit3.sum()), 'de', len(sb))
D.to_csv('show_bien_tiros.csv', index=False)
