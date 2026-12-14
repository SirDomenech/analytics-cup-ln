import json, glob, pandas as pd, numpy as np
import statsmodels.formula.api as smf
GAMES=[191313,114086,114099,114169,114234,114243,178442,179612,184439,188630]
shots=[]; mus=[]; show_ch=set()
for g in GAMES:
    d=json.load(open(sorted(glob.glob(f'/mnt/user-data/uploads/{g}_dynamic_events*'))[0]))
    for p in d['picks']:
        if p.get('scrDefType')=='show': show_ch.add((g, p['chanceId']))
    for s in d['shots']:
        shots.append(dict(game=g, shot=s['id'], f=s['startFrame'], shooter=s['shooterId'], sq=s['shotQuality'],
            dist=s['distance'], three=int(bool(s['three'])), cdd=s['closestDefDist'], contest=s['contestLevel'], chance=s['chanceId']))
    for m in d['matchups']:
        mus.append(dict(game=g, dfn=m['defPlayerId'], off=m['offPlayerId'], a=m['startFrame'], b=m['endFrame'], chance=m['chanceId']))
S=pd.DataFrame(shots).dropna(subset=['sq','dist','cdd','contest'])
mdl=smf.ols('sq ~ C(contest) + dist + three + cdd', data=S).fit()
S['residuo']=S.sq-mdl.predict(S)
S['show']=[(g,c) in show_ch for g,c in zip(S.game,S.chance)]
M=pd.DataFrame(mus)
M['show']=[(g,c) in show_ch for g,c in zip(M.game,M.chance)]
rows=[]
for s in S.itertuples():
    c=M[(M.game==s.game)&(M.off==s.shooter)&(M.a<=s.f)&(M.b>=s.f)]
    if len(c)==0: continue
    rows.append(dict(game=s.game, dfn=int(c.dfn.iloc[0]), show=bool(s.show), sq=s.sq, residuo=s.residuo))
A=pd.DataFrame(rows)
F=pd.read_csv('ficha_jugadores.csv'); F['playerId']=F.playerId.astype(int)
team=F.set_index('playerId').equipo
out=[]
for esq,mask_m,mask_a in [('Todas',M.show|~M.show, A.show|~A.show),('Agresiva (show)',M.show,A.show),('No agresiva',~M.show,~A.show)]:
    Ms=M[mask_m].copy(); As=A[mask_a].copy()
    Ms['dfn']=Ms.dfn.astype(int)
    asg=Ms.groupby('dfn').size().rename('defensas')
    per=As.groupby('dfn').agg(tiros_def=('sq','size'), calidad_permitida=('sq','mean'), pts_vs_esperado=('residuo','mean'))
    D=pd.concat([asg,per],axis=1).fillna({'defensas':0,'tiros_def':0}).reset_index().rename(columns={'index':'playerId','dfn':'playerId'})
    D['playerId']=D.playerId.astype(int)
    D['equipo']=D.playerId.map(team)
    tot=D.groupby('equipo').defensas.transform('sum')
    D['volumen_pct']=(100*D.defensas/tot).round(1)
    D['esquema']=esq
    out.append(D)
R=pd.concat(out,ignore_index=True).merge(F[['playerId','nombre','equipo']].rename(columns={'equipo':'eq'}),on='playerId',how='left')
R['equipo']=R.equipo.fillna(R.eq); R=R.drop(columns=['eq'])
R.to_csv('metricas_defensa_esquema.csv',index=False)
print(R.groupby('esquema').agg(jugadores=('playerId','nunique'), defensas=('defensas','sum'), tiros=('tiros_def','sum')).to_string())
print('tiros con show:', int(S.show.sum()), 'de', len(S))
