import os, json, glob
import numpy as np, pandas as pd
DATA='/mnt/user-data/uploads'
GAMES=['191313','114086','114099','114169','114234','114243','178442','179612','184439','188630']
def find(g,k): return sorted(glob.glob(os.path.join(DATA,f'{g}_{k}*')))[0]
D = pd.read_csv('show_bien_tiros.csv')
B = D[(D.scr=='show') & (D.llega.astype(bool)) & (D.avance<=5)].sort_values('residuo')
ros={}
info={}
for g in GAMES:
    gd=json.load(open(find(g,'game_data')))
    for t in ['homeTeam','awayTeam']:
        for p in gd[t]['players']: ros[p['playerId']]=f"{p['firstName']} {p['lastName']}"
    ev=json.load(open(find(g,'dynamic_events')))
    ch_shots={}
    for s in ev['shots']: ch_shots.setdefault(s['chanceId'],[]).append(s)
    for p in ev['picks']:
        for s in ch_shots.get(p['chanceId'],[]):
            info[(g,s['id'])]=dict(base=ros.get(p.get('ballhandlerDefId')), bloq=ros.get(p.get('screenerDefId')),
                                   tirador=ros.get(s['shooterId']), resultado=s['outcome'], contest=s['contestLevel'],
                                   dist_tiro=(round(s['distance'],1) if s['distance'] is not None else None), sq=(round(s['shotQuality'],2) if s['shotQuality'] is not None else None),
                                   pick_bhr=p['bhrDefType'])
rows=[]
for r in B.itertuples():
    i=info.get((str(r.game),r.shot),{})
    rows.append(dict(game=r.game, shot=r.shot, residuo=round(r.residuo,2), avance=round(r.avance,1), dist_base_llegada=None,
                     base=i.get('base'), bloq=i.get('bloq'), tirador=i.get('tirador'), resultado=i.get('resultado'),
                     contest=i.get('contest'), dist_tiro=i.get('dist_tiro'), calidad=i.get('sq'), defensa_base=r.bhr))
C=pd.DataFrame(rows)
print('show bien con residuo:', len(C))
print(C.head(12).to_string(index=False))
C.to_csv('casos_show_bien.csv', index=False)
