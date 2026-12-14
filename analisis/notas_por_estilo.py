import json, glob, pandas as pd, numpy as np
import statsmodels.formula.api as smf
GAMES=[191313,114086,114099,114169,114234,114243,178442,179612,184439,188630]
shots=[]; picks=[]; show_ch=set(); chance_of={}
for g in GAMES:
    d=json.load(open(sorted(glob.glob(f'/mnt/user-data/uploads/{g}_dynamic_events*'))[0]))
    for s in d['shots']:
        shots.append(dict(game=str(g), shot=s['id'], sq=s['shotQuality'], dist=s['distance'], three=int(bool(s['three'])),
                          cdd=s['closestDefDist'], contest=s['contestLevel'], chance=s['chanceId']))
    for p in d['picks']:
        picks.append(dict(game=str(g), chance=p['chanceId'], frame=p['frame'], bhd=p.get('ballhandlerDefId'), scd=p.get('screenerDefId'), scr=p.get('scrDefType')))
        if p.get('scrDefType')=='show': show_ch.add((str(g), p['chanceId']))
S=pd.DataFrame(shots).dropna(subset=['sq','dist','cdd','contest'])
mdl=smf.ols('sq ~ C(contest) + dist + three + cdd', data=S).fit()
S['residuo']=S.sq-mdl.predict(S)
S['show']=[(g,c) in show_ch for g,c in zip(S.game,S.chance)]
res_of={(r.game,r.shot):(r.residuo,r.show,r.chance) for r in S.itertuples()}
P=pd.DataFrame(picks); P['game']=P.game.astype(str)
BP=pd.read_pickle('bp.pkl') if False else None
# casos de base y bloqueador: bloqueos con pase y tiro (mismo conjunto que el análisis), defensor del pick más cercano
exec(open('exec_base.py').read().split("print('BP columns")[0])
BPd=ns['BP'].drop_duplicates(['game','shot'], keep='first')
rows=[]
for b in BPd.itertuples():
    key=(str(b.game), b.shot)
    if key not in res_of: continue
    residuo, show, chance = res_of[key]
    cand=P[(P.game==str(b.game))&(P.chance==chance)]
    if len(cand)==0: continue
    pk=cand.iloc[(cand.frame-b.t1).abs().argsort().iloc[0]]
    if pd.notna(pk.bhd): rows.append(dict(game=str(b.game), shot=b.shot, playerId=int(pk.bhd), rol='Defensor de base', residuo=residuo, show=show, def_reb=np.nan))
    if pd.notna(pk.scd): rows.append(dict(game=str(b.game), shot=b.shot, playerId=int(pk.scd), rol='Defensor del bloqueador', residuo=residuo, show=show, def_reb=np.nan))
C=pd.read_csv('casos_jugador_rol.csv'); C['game']=C.game.astype(str)
for r in C[C.rol.isin(['Ayuda fuerte','Ayuda debil','Last'])].itertuples():
    key=(r.game,r.shot)
    if key not in res_of: continue
    rows.append(dict(game=r.game, shot=r.shot, playerId=int(r.playerId), rol=r.rol, residuo=r.residuo, show=res_of[key][1], def_reb=np.nan))
RV=pd.read_csv('casos_rebote_ventaja.csv'); RV['game']=RV.game.astype(str)
for r in RV.itertuples():
    key=(r.game,r.shot)
    show = res_of[key][1] if key in res_of else False
    rows.append(dict(game=r.game, shot=r.shot, playerId=int(r.playerId), rol='Rebote (cerca del aro)', residuo=np.nan, show=show, def_reb=r.def_reb))
X=pd.DataFrame(rows).drop_duplicates(['game','shot','playerId','rol'])
X.to_csv('casos_todos_roles_estilo.csv', index=False)
print('casos por rol:', X.groupby('rol').size().to_dict())
