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
    need = set(frames); out = {}; ball = {}
    path = find(game, 'tracking_data'); op = gzip.open if path.endswith('.gz') else open
    rx = re.compile(r'"frameIdx": (\d+)')
    with op(path, 'rt') as f:
        for line in f:
            m = rx.search(line[:60])
            if m and int(m.group(1)) in need and '"homePlayers": []' not in line[:400]:
                x = json.loads(line); fr = int(m.group(1))
                out[fr] = {q['playerId']: np.array(q['xyz'][:2]) for q in x['homePlayers'] + x['awayPlayers']}
                ball[fr] = np.array(x['ball']['xyz'][:2])
    return out, ball

rows = []
for g in GAMES:
    ev = json.load(open(find(g, 'dynamic_events')))
    for s in ev['shots']:
        if None in (s['shotQuality'], s['distance'], s['closestDefDist'], s['contestLevel']): continue
        rows.append(dict(shot=s['id'], sq=s['shotQuality'], dist=s['distance'], contest=s['contestLevel'], three=float(bool(s['three'])), cdd=s['closestDefDist']))
S = pd.DataFrame(rows)
X = pd.get_dummies(S[['contest']], drop_first=True).astype(float); X['dist']=S.dist; X['three']=S.three; X['cdd']=S.cdd
mod = LinearRegression().fit(X, S.sq); S['residuo'] = S.sq - mod.predict(X)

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
        items.append(dict(game=g, shot=sh['id'], t1=q['startFrame'], fs=sh['startFrame'], rec=q['receiverId'], shooter=sh['shooterId'],
                          dfn=c['defPlayerIds'], mus=mus.get(p['chanceId'], []), dist=sh['distance']))
I = pd.DataFrame(items).merge(S[['shot','residuo']], on='shot', how='inner')
print('Bloqueos con pase, tiro y residuo:', len(I))

pos, ball = {}, {}
for g in GAMES:
    frames = set()
    for r in I[I.game == g].itertuples():
        frames.update(range(r.t1, r.fs + 1)); frames.add(r.fs - 12)
    p_, b_ = leer(g, frames)
    pos.update({(g, k): v for k, v in p_.items()}); ball.update({(g, k): v for k, v in b_.items()})

def asig(mus, defn, fr):
    for m in mus:
        if m['startFrame'] is not None and m['startFrame'] <= fr <= m['endFrame'] and m['defPlayerId'] == defn:
            return m['offPlayerId']
    return None

out = []
for r in I.itertuples():
    g = r.game
    bt = ball.get((g, r.t1)); rec1 = pos.get((g, r.t1), {}).get(r.rec)
    if bt is None or rec1 is None: continue
    lado_bal = np.sign(bt[1])
    s05 = pos.get((g, r.fs - 12), {}).get(r.shooter)
    if s05 is None: continue
    no_rec = [x for x in r.dfn if asig(r.mus, x, r.t1) != r.rec]
    helpers = []
    for x in no_rec:
        entra = False
        for fr in range(r.t1, r.fs + 1):
            a = pos.get((g, fr), {}).get(x); b = pos.get((g, fr), {}).get(r.rec)
            if a is not None and b is not None and np.linalg.norm(a - b) < 6: entra = True; break
        if not entra: continue
        px = pos.get((g, r.t1), {}).get(x)
        if px is None: continue
        helpers.append((x, 'fuerte' if np.sign(px[1]) == lado_bal else 'debil'))
    for tipo in ['fuerte', 'debil']:
        cands = [x for x, t in helpers if t == tipo and x in pos.get((g, r.fs-12), {})]
        if not cands: continue
        d05 = {x: float(np.linalg.norm(pos[(g, r.fs-12)][x] - s05)) for x in cands}
        x = min(d05, key=d05.get)
        c1 = d05[x] <= 6
        m = asig(r.mus, x, r.t1)
        libre = np.nan
        if m is not None and m in pos.get((g, r.fs), {}):
            mp = pos[(g, r.fs)][m]
            others = [float(np.linalg.norm(pos[(g, r.fs)][y] - mp)) for y in r.dfn if y != x and y in pos[(g, r.fs)]]
            libre = float(min(others) > 6) if others else np.nan
        out.append(dict(game=g, shot=r.shot, tipo=tipo, dist_05=d05[x], c1_llega=int(c1), libre=libre,
                        c2_no_abandona=(np.nan if np.isnan(libre) else int(libre == 0)), residuo=r.residuo, dist=r.dist))
R = pd.DataFrame(out)
R.to_csv('/home/claude/ac/ayuda_buena.csv', index=False)

def boot_diff(df, B=2000):
    games = df.game.unique(); v=[]
    for _ in range(B):
        pick = RNG.choice(games, size=len(games), replace=True)
        sub = pd.concat([df[df.game==g] for g in pick])
        a = sub[sub.buena==1].residuo; b = sub[sub.buena==0].residuo
        if len(a) > 5 and len(b) > 5: v.append(a.mean()-b.mean())
    return np.percentile(v, [2.5, 97.5])

for tipo in ['fuerte','debil']:
    d = R[(R.tipo==tipo)].dropna(subset=['c2_no_abandona']).copy()
    d['buena'] = ((d.c1_llega==1) & (d.c2_no_abandona==1)).astype(int)
    print(f'\n===== AYUDA {tipo.upper()} (n={len(d)}) =====')
    print(d.groupby(['c1_llega','c2_no_abandona']).agg(n=('residuo','size'), residuo_medio=('residuo','mean'), dist_tiro=('dist','mean')).round(3).to_string())
    a = d[d.buena==1].residuo; b = d[d.buena==0].residuo
    if len(a)>5 and len(b)>5:
        diff = a.mean()-b.mean(); lo,hi = boot_diff(d)
        fit = sm.OLS(d.residuo.astype(float), sm.add_constant(d[['buena','dist']].astype(float))).fit(cov_type='cluster', cov_kwds={'groups': d.game})
        print(f'Buena (llega + no abandona) vs no buena: diferencia = {diff:+.3f} · IC partidos [{lo:+.3f}, {hi:+.3f}] · MW p={stats.mannwhitneyu(a,b).pvalue:.4f} · n buena={len(a)}, no buena={len(b)}')
        print(f'Controlando distancia del tiro: {fit.params["buena"]:+.3f} (p cluster={fit.pvalues["buena"]:.4f})')
