import json, numpy as np, pandas as pd
exec(open('exec_base.py').read().split("print('BP columns")[0])
BP, S, pos_de, asignado, aro_de, cargar_eventos = ns['BP'], ns['S'], ns['pos_de'], ns['asignado'], ns['aro_de'], ns['cargar_eventos']
GAMES = ns['GAMES']
ros = {}
for g in GAMES:
    gd = json.load(open(f'/mnt/user-data/uploads/{g}_game_data.json')) if False else None
import glob, os
for g in GAMES:
    f = sorted(glob.glob(f'/mnt/user-data/uploads/{g}_game_data*'))[0]
    gd = json.load(open(f))
    for t in ['homeTeam','awayTeam']:
        for p in gd[t]['players']: ros[p['playerId']] = f"{p['firstName']} {p['lastName']}"
Sres = S.set_index(['game','shot'])
B = BP.drop_duplicates(['game','shot'], keep='first')
recs = []
for r in B.itertuples():
    if (r.game, r.shot) not in Sres.index: continue
    res = Sres.loc[(r.game, r.shot)]
    if isinstance(res, pd.DataFrame): res = res.iloc[0]
    P1, bt = pos_de(r.game, r.t1); Pf, _ = pos_de(r.game, r.fs); P05, _ = pos_de(r.game, r.fs - 12)
    if bt is None or r.rec not in P1 or r.shooter not in Pf: continue
    lado = np.sign(bt[1]); rim = aro_de(Pf[r.shooter])
    dfn = [x for x in r.dfn if x in Pf]
    no_rec = [x for x in dfn if x in P1 and asignado(r.mus, x, r.t1) != r.rec]
    ayudas = {}
    for x in no_rec:
        for fr in range(r.t1, r.fs + 1):
            P = pos_de(r.game, fr)[0]
            a, b = P.get(x), P.get(r.rec)
            if a is not None and b is not None and np.linalg.norm(a - b) < 6:
                ayudas[x] = 'fuerte' if np.sign(P1[x][1]) == lado else 'debil'; break
    buena = {}
    for x, tipo in ayudas.items():
        ok_llega = x in P05 and r.shooter in P05 and np.linalg.norm(P05[x] - P05[r.shooter]) <= 6
        att = asignado(r.mus, x, r.fs)
        ok_no_abandona = att in Pf and any(y != x and y in Pf and np.linalg.norm(Pf[y] - Pf[att]) <= 6 for y in dfn)
        buena[x] = bool(ok_llega and ok_no_abandona)
    # last: no asignado al receptor más cercano al aro, en lado débil y a <6 pies de su atacante
    last_p = None
    cand = [x for x in no_rec if x in Pf]
    if cand:
        xl = min(cand, key=lambda x: np.linalg.norm(Pf[x] - rim))
        at = asignado(r.mus, xl, r.fs)
        if at in Pf and np.sign(P1.get(xl, np.array([0,0]))[1]) != lado and np.linalg.norm(Pf[xl] - Pf[at]) < 6:
            last_p = xl
    near = [x for x in dfn if np.linalg.norm(Pf[x] - rim) <= 10]
    for x in ayudas: recs.append(dict(game=r.game, shot=r.shot, playerId=x, rol=f'Ayuda {ayudas[x]}', buena=int(buena[x]), residuo=res.residuo, def_reb=res.def_reb))
    if last_p is not None: recs.append(dict(game=r.game, shot=r.shot, playerId=last_p, rol='Last', buena=np.nan, residuo=res.residuo, def_reb=res.def_reb))
    for x in near: recs.append(dict(game=r.game, shot=r.shot, playerId=x, rol='Rebote (cerca del aro)', buena=np.nan, residuo=res.residuo, def_reb=res.def_reb))
E = pd.DataFrame(recs).drop_duplicates(['game','shot','playerId','rol'])
print('registros jugador-tiro:', len(E))
E['nombre'] = E.playerId.map(lambda x: ros.get(x, str(x)))
mu = S.residuo.mean(); K = 20
def nota(df, col, invert):
    g = df.groupby('playerId').agg(n=(col,'size'), media=(col,'mean')).reset_index()
    g['ajustado'] = (g.n/(g.n+K))*(g.media - (mu if col=='residuo' else df[col].mean()))
    val = g.n >= 15; g['nota'] = np.nan
    if val.sum() >= 5:
        q = pd.qcut(g.loc[val,'ajustado'].rank(method='first'), 5, labels=[1,2,3,4,5]).astype(int)
        g.loc[val,'nota'] = (6 - q) if invert else q
    return g
out = []
for rol, d in E.groupby('rol'):
    if rol.startswith('Rebote'):
        g = nota(d.assign(v=d.def_reb), 'v', invert=False)
        g['metrica'] = 'rebote defensivo (%)'
        g['media'] = g.media * 100
    else:
        g = nota(d.assign(v=d.residuo), 'v' if False else 'residuo', invert=True)
        g['metrica'] = 'residuo (negativo = mejor)'
    g['rol'] = rol
    if rol.startswith('Ayuda'):
        bu = d.groupby('playerId').buena.mean().rename('pct_buena').reset_index()
        g = g.merge(bu, on='playerId', how='left')
    out.append(g)
T = pd.concat(out, ignore_index=True)
T['nombre'] = T.playerId.map(lambda x: ros.get(x, str(x)))
T = T[['playerId','nombre','rol','n','media','metrica','nota'] + (['pct_buena'] if 'pct_buena' in T else [])]
T.to_csv('jugadores_paso2.csv', index=False)
E.to_csv('casos_jugador_rol.csv', index=False)
print(T.dropna(subset=['nota']).groupby('rol').size().to_string())
print()
print(T[T.nota.notna()].sort_values(['rol','nota'], ascending=[True,False]).round(2).head(40).to_string(index=False))
