import json, glob, pandas as pd, numpy as np
import statsmodels.formula.api as smf
GAMES=[191313,114086,114099,114169,114234,114243,178442,179612,184439,188630]
shots=[]; mus=[]
for g in GAMES:
    d=json.load(open(sorted(glob.glob(f'/mnt/user-data/uploads/{g}_dynamic_events*'))[0]))
    for s in d['shots']:
        shots.append(dict(game=g, shot=s['id'], f=s['startFrame'], shooter=s['shooterId'], sq=s['shotQuality'],
            dist=s['distance'], three=int(bool(s['three'])), cdd=s['closestDefDist'], contest=s['contestLevel']))
    for m in d['matchups']:
        mus.append(dict(game=g, dfn=m['defPlayerId'], off=m['offPlayerId'], a=m['startFrame'], b=m['endFrame']))
S=pd.DataFrame(shots).dropna(subset=['sq','dist','cdd','contest'])
mdl=smf.ols('sq ~ C(contest) + dist + three + cdd', data=S).fit()
print('R2', round(mdl.rsquared,3), 'n', len(S))
S['esperada']=mdl.predict(S); S['residuo']=S.sq-S.esperada
M=pd.DataFrame(mus)
# defensor asignado al tirador en el frame del tiro
rows=[]
for s in S.itertuples():
    c=M[(M.game==s.game)&(M.off==s.shooter)&(M.a<=s.f)&(M.b>=s.f)]
    if len(c)==0: continue
    rows.append(dict(game=s.game, shot=s.shot, dfn=int(c.dfn.iloc[0]), sq=s.sq, residuo=s.residuo))
A=pd.DataFrame(rows)
print('tiros con defensor asignado', len(A))
per=A.groupby('dfn').agg(tiros_def=('sq','size'), calidad_permitida=('sq','mean'), pts_vs_esperado=('residuo','mean')).reset_index()
asg=M.groupby('dfn').size().rename('defensas').reset_index()
D=asg.merge(per,on='dfn',how='outer').fillna({'tiros_def':0,'defensas':0})
F=pd.read_csv('ficha_jugadores.csv')
D=D.rename(columns={'dfn':'playerId'}); D['playerId']=D.playerId.astype(int)
D=D.merge(F,on='playerId',how='left')
tot=D.groupby('equipo').defensas.transform('sum')
D['volumen_pct']=(100*D.defensas/tot).round(1)
D.to_csv('metricas_defensa_jugador.csv',index=False)
print(D.sort_values('defensas',ascending=False).head(8)[['nombre','equipo','defensas','volumen_pct','tiros_def','calidad_permitida','pts_vs_esperado']].round(2).to_string(index=False))
