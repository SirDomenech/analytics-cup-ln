import os, json, glob, gzip, re
import numpy as np, pandas as pd
from scipy import stats
import statsmodels.api as sm
from sklearn.linear_model import LinearRegression
DATA = '/mnt/user-data/uploads'
AGG = '/mnt/user-data/attachments/3e220f99-e015-5b77-a683-a8764405db8e/eed96037-acb_shotsaggregates_20252026_1.csv'
GAMES = ['191313','114086','114099','114169','114234','114243','178442','179612','184439','188630']
def find(g, k): return sorted(glob.glob(os.path.join(DATA, f'{g}_{k}*')))[0]
agg = pd.read_csv(AGG)[['player_id','three_pt_percentage','attempts']].sort_values('attempts', ascending=False).drop_duplicates('player_id')

# residuo
rows, shots_all = [], []
for g in GAMES:
    ev = json.load(open(find(g, 'dynamic_events')))
    reb = {}
    for r in ev['rebounds']:
        if r.get('shotId') is not None: reb[r['shotId']] = bool(r['defensive'])
    for s in ev['shots']:
        shots_all.append(dict(game=g, shot=s['id'], chance=s['chanceId'], fs=s['startFrame'], shooter=s['shooterId'], off=s['offTeamId'],
                              dist=s['distance'], three=float(bool(s['three'])), cdd=s['closestDefDist'], contest=s['contestLevel'], sq=s['shotQuality'],
                              def_reb=(np.nan if s['id'] not in reb else float(reb[s['id']]))))
        if None not in (s['shotQuality'], s['distance'], s['closestDefDist'], s['contestLevel']):
            rows.append(dict(shot=s['id'], sq=s['shotQuality'], dist=s['distance'], contest=s['contestLevel'], three=float(bool(s['three'])), cdd=s['closestDefDist']))
S = pd.DataFrame(rows)
X = pd.get_dummies(S[['contest']], drop_first=True).astype(float); X['dist']=S.dist; X['three']=S.three; X['cdd']=S.cdd
S['residuo'] = S.sq - LinearRegression().fit(X, S.sq).predict(X)
T = pd.DataFrame(shots_all).merge(S[['shot','residuo']], on='shot', how='left')
T = T.merge(agg, left_on='shooter', right_on='player_id', how='left')

# posiciones en el momento del tiro, con equipo ofensivo
pos, offlist = {}, {}
for g in GAMES:
    frames = set(T[T.game==g].fs.dropna().astype(int))
    path = find(g, 'tracking_data'); op = gzip.open if path.endswith('.gz') else open
    rx = re.compile(r'"frameIdx": (\d+)')
    with op(path,'rt') as f:
        for line in f:
            m = rx.search(line[:60])
            if m and int(m.group(1)) in frames and '"homePlayers": []' not in line[:400]:
                x = json.loads(line); fr = int(m.group(1))
                pos[(g,fr)] = (
                    {q['playerId']: np.array(q['xyz'][:2]) for q in x['homePlayers']},
                    {q['playerId']: np.array(q['xyz'][:2]) for q in x['awayPlayers']})
res = []
for r in T.itertuples():
    key = (r.game, int(r.fs)) if not np.isnan(r.fs) else None
    if key not in pos: continue
    H, A = pos[key]
    off_pl = H if r.shooter in H else A if r.shooter in A else None
    if off_pl is None: continue
    def_pl = A if off_pl is H else H
    sh = off_pl[r.shooter]
    rim = np.array([40.75 if sh[0] >= 0 else -40.75, 0.0])
    for R in (6, 10):
        d_in = sum(1 for p in def_pl.values() if np.linalg.norm(p-rim) <= R)
        o_in = sum(1 for k,p in off_pl.items() if k != r.shooter and np.linalg.norm(p-rim) <= R)
        res.append(dict(shot=r.shot, R=R, n_def=d_in, n_off=o_in, ventaja=d_in-o_in))
P = pd.DataFrame(res)
W = P.copy(); W = W[W.R==6][['shot']].copy()
for R in (6,10):
    q = P[P.R==R][['shot','n_def','n_off','ventaja']].rename(columns={'n_def':f'n_def_{R}','n_off':f'n_off_{R}','ventaja':f'ventaja_{R}'})
    W = W.merge(q, on='shot', how='outer') if R==10 else W.merge(q, on='shot', how='left')
T2 = T.drop_duplicates('shot').merge(W, on='shot', how='left')
T2.to_csv('/home/claude/ac/show_rebote_tiros.csv', index=False)

print('Tiros con rebote registrado:', int(T2.def_reb.notna().sum()), '| defensivo:', int((T2.def_reb==1).sum()), '| ofensivo:', int((T2.def_reb==0).sum()))
d = T2.dropna(subset=['def_reb','ventaja_10'])
print('\n== REBOTE: ventaja posicional en el tiro (radio 10 pies) ==')
print(d.groupby('ventaja_10').agg(n=('def_reb','size'), pct_reb_def=('def_reb','mean')).assign(pct_reb_def=lambda x: (x.pct_reb_def*100).round(1)).to_string())
rho, p = stats.spearmanr(d.ventaja_10, d.def_reb); print(f'Spearman ventaja vs rebote defensivo: ρ={rho:+.3f} p={p:.4f} n={len(d)}')
for R in (6,10):
    dd = T2.dropna(subset=['def_reb', f'ventaja_{R}', 'dist']).copy()
    lr = sm.Logit(dd.def_reb, sm.add_constant(dd[[f'ventaja_{R}','dist']].astype(float))).fit(disp=0)
    print(f'Radio {R} pies, logit controlando distancia: OR por jugador de ventaja = {np.exp(lr.params[f"ventaja_{R}"]):.2f} (p={lr.pvalues[f"ventaja_{R}"]:.4f})')

print('\n== SHOW: residuo por variante de defensa al base (solo bloqueos con show) ==')

# ---- SHOW: variante de defensa al base vs residuo ----
var = {}
for g in GAMES:
    ev = json.load(open(find(g, 'dynamic_events')))
    for p in ev['picks']:
        var[(g, p['chanceId'])] = (p['scrDefType'], p['bhrDefType'])
T2['game'] = T2.game.astype(str)
T2['scr'] = [var.get((g, c), (None,None))[0] for g,c in zip(T2.game, T2.chance)]
T2['bhr'] = [var.get((g, c), (None,None))[1] for g,c in zip(T2.game, T2.chance)]
Sh = T2[(T2.scr=='show') & T2.residuo.notna() & T2.bhr.isin(['over','under'])].copy()
Sh['under'] = (Sh.bhr=='under').astype(int)
Sh['threat'] = (Sh.three_pt_percentage - Sh.three_pt_percentage.mean())/Sh.three_pt_percentage.std()
print(f'\n== SHOW: tiros con show y defensa al base over/under: {len(Sh)} ({int(Sh.under.sum())} under) ==')
print(Sh.groupby('bhr').agg(n=('residuo','size'), residuo=('residuo','mean'), dist=('dist','mean'), threat=('three_pt_percentage','mean')).round(2).to_string())
Xs = sm.add_constant(pd.concat([Sh[['under','dist']].astype(float)], axis=1))
fit = sm.OLS(Sh.residuo.astype(float), Xs).fit(cov_type='cluster', cov_kwds={'groups': Sh.game})
print(f"Residuo ~ under + distancia: under = {fit.params['under']:+.2f} (p cluster={fit.pvalues['under']:.4f})")
Sh2 = Sh.dropna(subset=['threat'])
Xs2 = sm.add_constant(Sh2[['under','dist','threat']].astype(float))
fit2 = sm.OLS(Sh2.residuo.astype(float), Xs2).fit(cov_type='cluster', cov_kwds={'groups': Sh2.game})
print(f"+ amenaza del tirador: under = {fit2.params['under']:+.2f} (p={fit2.pvalues['under']:.4f}) · amenaza = {fit2.params['threat']:+.2f} (p={fit2.pvalues['threat']:.4f}) · n={len(Sh2)}")
