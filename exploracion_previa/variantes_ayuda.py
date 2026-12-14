import os, json, glob, gzip, re
import numpy as np, pandas as pd
DATA = '/mnt/user-data/uploads'
GAMES = ['191313','114086','114099','114169','114234','114243','178442','179612','184439','188630']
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

# 1. Bloqueos con pase y tiro, con su variante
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
        items.append(dict(game=g, shot=sh['id'], scr=p['scrDefType'], bhr=p['bhrDefType'], t1=q['startFrame'], fs=sh['startFrame'],
                          rec=q['receiverId'], shooter=sh['shooterId'], dfn=c['defPlayerIds'], mus=mus.get(p['chanceId'], [])))
I = pd.DataFrame(items)
print('Bloqueos con pase y tiro:', len(I))

# 2. Posiciones y balón entre pase y tiro
pos, ball = {}, {}
for g in GAMES:
    frames = set()
    for r in I[I.game == g].itertuples(): frames.update(range(r.t1, r.fs + 1))
    p_, b_ = leer(g, frames)
    pos.update({(g, k): v for k, v in p_.items()}); ball.update({(g, k): v for k, v in b_.items()})

def asig(r, defn, fr):
    for m in r.mus:
        if m['startFrame'] is not None and m['startFrame'] <= fr <= m['endFrame'] and m['defPlayerId'] == defn:
            return m['offPlayerId']
    return None

# 3. Clasificar ayudas y last por tiro
out = []
for r in I.itertuples():
    g = r.game
    bt = ball.get((g, r.t1)); rec_t1 = pos.get((g, r.t1), {}).get(r.rec)
    sh_fs = pos.get((g, r.fs), {}).get(r.shooter)
    if bt is None or rec_t1 is None or sh_fs is None: continue
    # aro más cercano al tirador en el tiro
    aro = np.array([40.75 if sh_fs[0] >= 0 else -40.75, 0.0])
    lado_bal = np.sign(bt[1])
    no_rec = [x for x in r.dfn if asig(r, x, r.t1) != r.rec]
    tiene = dict(fuerte=False, debil=False, last_=False)
    for x in no_rec:
        # ¿es ayuda? entra a < 6 pies del receptor entre el pase y el tiro
        entra = False
        for fr in range(r.t1, r.fs + 1):
            a = pos.get((g, fr), {}).get(x); b = pos.get((g, fr), {}).get(r.rec)
            if a is not None and b is not None and np.linalg.norm(a - b) < 6: entra = True; break
        if not entra: continue
        px = pos.get((g, r.t1), {}).get(x)
        if px is None: continue
        if np.sign(px[1]) == lado_bal: tiene['fuerte'] = True
        else: tiene['debil'] = True
    # last: no asignado al receptor, más cercano al aro en el tiro, en lado débil
    cand = [(np.linalg.norm(pos[(g, r.fs)][x] - aro), x) for x in no_rec if x in pos.get((g, r.fs), {})]
    if cand:
        _, xl = min(cand)
        pl_ = pos.get((g, r.t1), {}).get(xl)
        if pl_ is not None and np.sign(pl_[1]) != lado_bal: tiene['last_'] = True
    out.append(dict(game=g, shot=r.shot, scr=r.scr, bhr=r.bhr, **tiene))

R = pd.DataFrame(out)
R['variante'] = R.scr + ' / ' + R.bhr
R.to_csv('/home/claude/ac/variantes_ayuda.csv', index=False)
print('Tiros clasificados:', len(R))
print('Presencia de ayuda fuerte:', int(R.fuerte.sum()), '| débil:', int(R.debil.sum()), '| last:', int(R.last_.sum()))
for k, lab in [('fuerte','FUERTE'),('debil','DÉBIL'),('last_','LAST')]:
    sub = R[R[k]]
    print(f'\n== {lab}: n={len(sub)} ==')
    vc = sub.variante.value_counts()
    print(pd.DataFrame({'n': vc, '%': (vc/len(sub)*100).round(1)}).head(8).to_string())
