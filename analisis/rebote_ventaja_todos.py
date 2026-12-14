import numpy as np, pandas as pd
exec(open('exec_base.py').read().split("print('BP columns")[0])
BP, S, pos_de, aro_de = ns['BP'], ns['S'], ns['pos_de'], ns['aro_de']
Sres = S.set_index(['game','shot'])
B = BP.drop_duplicates(['game','shot'], keep='first')
rows = []
for r in B.itertuples():
    if (r.game, r.shot) not in Sres.index: continue
    Pf, _ = pos_de(r.game, r.fs)
    if r.shooter not in Pf: continue
    rim = aro_de(Pf[r.shooter])
    dfn = [x for x in r.dfn if x in Pf]
    n_def = sum(1 for x in dfn if np.linalg.norm(Pf[x] - rim) <= 10)
    n_of = sum(1 for k, p in Pf.items() if k not in dfn and k != r.shooter and np.linalg.norm(p - rim) <= 10)
    res = Sres.loc[(r.game, r.shot)]
    if isinstance(res, pd.DataFrame): res = res.iloc[0]
    rows.append(dict(game=str(r.game), shot=r.shot, ventaja=n_def - n_of, def_reb=res.def_reb,
                     dfn_cerca=[x for x in dfn if np.linalg.norm(Pf[x] - rim) <= 10]))
T = pd.DataFrame(rows)
T['dfn_cerca'] = T.dfn_cerca.apply(lambda l: ';'.join(str(int(x)) for x in l))
T.to_csv('ventaja_por_tiro_todos.csv', index=False)
print('tiros', len(T), '| ventaja>=1:', int((T.ventaja >= 1).sum()))
print(T.ventaja.value_counts().sort_index().to_dict())
