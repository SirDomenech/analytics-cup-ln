import os, json, glob
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression
DATA = '/mnt/user-data/uploads'
GAMES = ['191313','114086','114099','114169','114234','114243','178442','179612','184439','188630']
def find(g, k): return sorted(glob.glob(os.path.join(DATA, f'{g}_{k}*')))[0]

# residuo por tiro
rows = []
for g in GAMES:
    ev = json.load(open(find(g, 'dynamic_events')))
    for s in ev['shots']:
        if None in (s['shotQuality'], s['distance'], s['closestDefDist'], s['contestLevel']): continue
        rows.append(dict(game=g, shot=s['id'], chance=s['chanceId'], sq=s['shotQuality'], dist=s['distance'],
                         contest=s['contestLevel'], three=float(bool(s['three'])), cdd=s['closestDefDist']))
S = pd.DataFrame(rows)
X = pd.get_dummies(S[['contest']], drop_first=True).astype(float); X['dist']=S.dist; X['three']=S.three; X['cdd']=S.cdd
S['residuo'] = S.sq - LinearRegression().fit(X, S.sq).predict(X)
S = S.drop_duplicates(['game','shot'])

# roster
roster = {}
ev_rows = []
for g in GAMES:
    gd = json.load(open(find(g, 'game_data')))
    for t in ['homeTeam','awayTeam']:
        for p in gd[t]['players']:
            roster[p['playerId']] = dict(nombre=f"{p['firstName']} {p['lastName']}", equipo=gd[t]['teamName'])
    ev = json.load(open(find(g, 'dynamic_events')))
    cid_shots = {}
    for s in ev['shots']: cid_shots.setdefault(s['chanceId'], []).append(s['id'])
    for p in ev['picks']:
        for sid in cid_shots.get(p['chanceId'], []):
            if (g, sid) not in set(zip(S.game, S.shot)): continue
            ev_rows.append(dict(game=g, shot=sid, rol_base=p.get('ballhandlerDefId'), rol_bloq=p.get('screenerDefId'),
                                scr=p['scrDefType'], bhr=p['bhrDefType']))
E = pd.DataFrame(ev_rows).merge(S[['game','shot','residuo']], on=['game','shot'])
mu = S.residuo.mean()
K = 20  # peso: casos de credibilidad

def puntuar(col, rol):
    d = E.dropna(subset=[col]).copy(); d[col] = d[col].astype(int)
    d = d.drop_duplicates(['game','shot',col])  # un caso por tiro y jugador
    g = d.groupby(col).residuo.agg(['size','mean']).reset_index().rename(columns={col:'playerId','size':'n','mean':'media'})
    g['n'] = g.n.astype(int)
    g['ajustado'] = (g.n/(g.n+K))*(g.media-mu)   # desviación de la media, encogida hacia 0 con pocos casos
    valorado = g.n >= 15
    g['nota'] = np.nan
    if valorado.sum() >= 5:
        q = pd.qcut(g.loc[valorado,'ajustado'].rank(method='first'), 5, labels=[1,2,3,4,5]).astype(int)
        # menor residuo = mejor nota: invertir
        g.loc[valorado,'nota'] = 6 - q
    g['rol'] = rol
    return g

B = puntuar('rol_base', 'Defensor de base')
L = puntuar('rol_bloq', 'Defensor del bloqueador')
T = pd.concat([B, L], ignore_index=True)
T['nombre'] = T.playerId.map(lambda x: roster.get(x, {}).get('nombre', str(x)))
T['equipo'] = T.playerId.map(lambda x: roster.get(x, {}).get('equipo', ''))
T['posicion_cancha'] = ''
T = T[['playerId','nombre','equipo','posicion_cancha','rol','n','media','ajustado','nota']].sort_values(['rol','nota'], ascending=[True,False])
print('Media de residuo en la muestra:', round(mu,2))
print('Jugadores valorados (n>=15) por rol:')
print(T.dropna(subset=['nota']).groupby('rol').size().to_string())
print()
print(T[T.nota.notna()].round(2).to_string(index=False))
T.to_csv('jugadores_roles.csv', index=False)
pd.DataFrame([dict(playerId=k, nombre=v['nombre'], equipo=v['equipo'], posicion_cancha='') for k,v in roster.items()]).sort_values(['equipo','nombre']).to_csv('plantilla_posiciones.csv', index=False)
print('plantilla jugadores:', len(roster))
