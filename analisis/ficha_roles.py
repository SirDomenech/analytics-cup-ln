import json, glob, pandas as pd, numpy as np
from collections import Counter, defaultdict
GAMES=[191313,114086,114099,114169,114234,114243,178442,179612,184439,188630]
plant=pd.read_csv('plantilla_posiciones.csv')
plant['playerId']=plant.playerId.astype(int)
# ---- roles de base y bloqueador (ya calculados, K=20, n>=15)
jr=pd.read_csv('jugadores_roles.csv'); jr['playerId']=jr.playerId.astype(int)
# ---- roles de ayudas, last y rebote (paso 2)
cr=pd.read_csv('casos_jugador_rol.csv'); cr['playerId']=cr.playerId.astype(int)
mu=cr.residuo.mean(); K=20
def nota_tabla(df, col, invert, rol_name, metrica, media_fn):
    g=df.groupby('playerId').agg(n=(col,'size'),media=(col,'mean')).reset_index()
    g['ajustado']=(g.n/(g.n+K))*(g.media-(mu if col=='residuo' else df[col].mean()))
    g['nota']=np.nan
    val=g.n>=15
    if val.sum()>=5:
        q=pd.qcut(g.loc[val,'ajustado'].rank(method='first'),5,labels=[1,2,3,4,5]).astype(int)
        g.loc[val,'nota']=(6-q) if invert else q
    g['rol']=rol_name; g['metrica']=metrica
    return g
parts=[]
for rol,d in cr.groupby('rol'):
    if rol.startswith('Rebote'):
        parts.append(nota_tabla(d.assign(v=d.def_reb*100),'v',False,'Rebote (cerca del aro)','% rebote defensivo',None))
    else:
        g=nota_tabla(d,'residuo',True,rol,'residuo medio (negativo = mejor)',None)
        if rol.startswith('Ayuda'):
            b=d.groupby('playerId').buena.mean().rename('pct_buena').reset_index()
            g=g.merge(b,on='playerId',how='left')
        parts.append(g)
# base y bloqueador: vienen de jugadores_roles.csv (ya tienen n, media, nota)
for rol_csv,rol_nombre in [('Defensor de base','Defensor de base'),]:
    pass
for rol in jr.rol.unique():
    d=jr[jr.rol==rol]
    g=pd.DataFrame({'playerId':d.playerId,'n':d.n,'media':d.media,'ajustado':d.ajustado,'nota':d.nota,'rol':rol,'metrica':'residuo medio (negativo = mejor)'})
    parts.append(g)
R=pd.concat(parts,ignore_index=True)
R=R[R.n>=3]  # incluye tabla orientativa; el dashboard filtra nota
R.to_csv('roles_por_jugador.csv',index=False)
# ---- recurso de bloqueo: cobertura usada por defensor del bloqueador (scr) y del base (bhr)
recs_scr=defaultdict(Counter); recs_bhr=defaultdict(Counter)
for g in GAMES:
    f=sorted(glob.glob(f'/mnt/user-data/uploads/{g}_dynamic_events*'))[0]
    d=json.load(open(f))
    for p in d['picks']:
        if p.get('screenerDefId') and p.get('scrDefType'): recs_scr[int(p['screenerDefId'])][p['scrDefType']]+=1
        if p.get('ballhandlerDefId') and p.get('bhrDefType'): recs_bhr[int(p['ballhandlerDefId'])][p['bhrDefType']]+=1
rows=[]
for pid in set(recs_scr)|set(recs_bhr):
    for tipo,src in [('Defensor del bloqueador',recs_scr),('Defensor del base (bloqueo)',recs_bhr)]:
        c=src.get(pid)
        if not c: continue
        tot=sum(c.values()); top,cnt=c.most_common(1)[0]
        rows.append(dict(playerId=pid,posicion_bloqueo=tipo,n_bloqueos=tot,recurso_principal=top,pct_principal=round(100*cnt/tot,1),
                         distribucion=' · '.join(f'{k} {round(100*v/tot)}%' for k,v in c.most_common())))
B=pd.DataFrame(rows)
B.to_csv('recursos_bloqueo.csv',index=False)
# ---- ficha: un jugador por fila
ficha=plant[['playerId','nombre','equipo','posicion_cancha']].copy()
ficha.to_csv('ficha_jugadores.csv',index=False)
print('roles filas:',len(R), R.groupby('rol').nota.count().to_dict())
print('recursos filas:',len(B)); print(B.sort_values('n_bloqueos',ascending=False).head(12).to_string(index=False))
