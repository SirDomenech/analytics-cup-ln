import os, json, glob, gzip, re
import numpy as np, pandas as pd
from scipy import stats
import statsmodels.api as sm
DATA = '/mnt/user-data/uploads'
GAMES = ['191313','114086','114099','114169','114234','114243','178442','179612','184439','188630']
def find(g, k): return sorted(glob.glob(os.path.join(DATA, f'{g}_{k}*')))[0]

def leer(game, frames):
    need = set(frames); pos = {}; spd = {}; ball = {}
    path = find(game, 'tracking_data'); op = gzip.open if path.endswith('.gz') else open
    rx = re.compile(r'"frameIdx": (\d+)')
    with op(path, 'rt') as f:
        for line in f:
            m = rx.search(line[:60])
            if m and int(m.group(1)) in need and '"homePlayers": []' not in line[:400]:
                x = json.loads(line); fr = int(m.group(1))
                pl = x['homePlayers'] + x['awayPlayers']
                pos[fr] = {q['playerId']: np.array(q['xyz'][:2]) for q in pl}
                spd[fr] = {q['playerId']: q.get('speed') for q in pl}
                ball[fr] = np.array(x['ball']['xyz'][:2]) if x.get('ball') and 'xyz' in x['ball'] else None
    return pos, spd, ball

# residuo y tiros (para tirador: % triple y SQ media en la muestra)
rows = []
for g in GAMES:
    ev = json.load(open(find(g, 'dynamic_events')))
    for s in ev['shots']:
        rows.append(dict(game=g, shot=s['id'], shooter=s['shooterId'], three=bool(s['three']), outcome=bool(s['outcome']),
                         sq=s['shotQuality'], dist=s['distance'], contest=s['contestLevel'], cdd=s['closestDefDist']))
Sh = pd.DataFrame(rows)
G = pd.read_pickle('/home/claude/ac/ayuda_buena.csv') if False else None
R = pd.read_csv('/home/claude/ac/ayuda_buena.csv', dtype={'game': str})

# tiradores: % de acierto y % triples en la muestra (descriptivo)
tir = Sh.groupby('shooter').agg(n=('shot','size'), acierto=('outcome','mean'), triples=('three','mean'), sq_media=('sq','mean')).reset_index()
Sh = Sh.merge(tir[['shooter','n']], on='shooter', how='left')

# bloqueos: posiciones del ayudante y del tirador al inicio del pase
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
                          dfn=c['defPlayerIds'], mus=mus.get(p['chanceId'], [])))
I = pd.DataFrame(items)
pos, spd, ball = {}, {}, {}
for g in GAMES:
    fr_ = set()
    for r in I[I.game==g].itertuples(): fr_.update([r.t1, r.fs-12, r.fs])
    a, b, c_ = leer(g, fr_)
    pos.update({(g,k):v for k,v in a.items()}); spd.update({(g,k):v for k,v in b.items()}); ball.update({(g,k):v for k,v in c_.items()})

def asig(mus, defn, fr):
    for m in mus:
        if m['startFrame'] is not None and m['startFrame'] <= fr <= m['endFrame'] and m['defPlayerId'] == defn: return m['offPlayerId']
    return None

feat = []
for r in I.itertuples():
    g = r.game
    P = pos.get((g, r.t1), {}); bt = ball.get((g, r.t1))
    if bt is None: continue
    for x in r.dfn:
        if asig(r.mus, x, r.t1) == r.rec or x not in P: continue
        px = P[x]
        basket = np.array([40.75 if px[0] >= 0 else -40.75, 0.0])
        feat.append(dict(game=g, shot=r.shot, helper=x, d_balon_t1=float(np.linalg.norm(px-bt)), d_aro_t1=float(np.linalg.norm(px-basket)),
                         vel_t1=spd.get((g,r.t1),{}).get(x), shooter=r.shooter))
F = pd.DataFrame(feat); F['game']=F['game'].astype(str)
# mantener para cada tiro la ayuda más cercana al tirador a 0,5 s (igual que ayuda_buena)
R2 = R.merge(pd.DataFrame(I[['game','shot','shooter']]), on=['game','shot'], how='left')
R2 = R2.merge(tir[['shooter','acierto','triples','sq_media','n']], on='shooter', how='left')
R2 = R2.dropna(subset=['c2_no_abandona','c1_llega'])
R2['buena'] = ((R2.c1_llega==1)&(R2.c2_no_abandona==1)).astype(int)
print('Casos (tiro x tipo de ayuda):', len(R2), '| buenas:', int(R2.buena.sum()))

print('\n== Tirador: acierto y triples de la muestra (descriptivo, n = tiros del tirador) ==')
print(R2.groupby('buena')[['acierto','triples','sq_media','n']].mean().round(3).to_string())

print('\n== Correlaciones con buena (Spearman, por tipo de ayuda) ==')
for tipo in ['fuerte','debil']:
    d = R2[R2.tipo==tipo]
    for col in ['acierto','triples','sq_media','sq' if 'sq' in d else 'dist_05','dist']:
        if col not in d or d[col].nunique()<3: continue
        rho,p = stats.spearmanr(d[col], d.buena, nan_policy='omit')
        print(f'{tipo:7s} {col:10s} ρ={rho:+.3f} p={p:.3f} n={d[col].notna().sum()}')

print('\n== Posición previa del ayudante (inicio del pase), ayudas que llegan ==')
ff = F.groupby(['game','shot']).agg(d_balon_t1=('d_balon_t1','min'), d_aro_t1=('d_aro_t1','min'), vel_t1=('vel_t1','mean')).reset_index()
R3 = R2.merge(ff, on=['game','shot'], how='left').dropna(subset=['d_balon_t1'])
for col in ['d_balon_t1','d_aro_t1','vel_t1']:
    for tipo in ['fuerte','debil']:
        d = R3[R3.tipo==tipo].dropna(subset=[col])
        if d[col].nunique()<3: continue
        rho,p = stats.spearmanr(d[col], d.buena)
        print(f'{tipo:7s} {col:12s} ρ={rho:+.3f} p={p:.3f} n={len(d)}')
R3.to_csv('/home/claude/ac/factores_ayuda.csv', index=False)
