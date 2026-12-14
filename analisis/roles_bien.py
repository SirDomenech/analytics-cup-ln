import pandas as pd, numpy as np, statsmodels.api as sm
from scipy import stats
def ols(d, y, xs):
    d = d.dropna(subset=[y]+xs).copy(); d['g'] = d.game.astype('category').cat.codes
    f = sm.OLS(d[y].astype(float), sm.add_constant(d[xs].astype(float))).fit(cov_type='cluster', cov_kwds={'groups': d.g})
    return f, len(d)
def comp(nombre, d, var, bien_col, ctrl=('dist',), y='residuo', esperado='bien < mal'):
    a = d[d[bien_col]==1][y]; b = d[d[bien_col]==0][y]
    if len(a) < 5 or len(b) < 5: print(f'{nombre}: n insuficiente (bien={len(a)}, mal={len(b)})'); return
    f, n = ols(d.assign(bien01=d[bien_col].astype(float)), y, ['bien01'] + list(ctrl))
    p_mw = stats.mannwhitneyu(a, b).pvalue
    print(f'{nombre} (n={n}): bien={len(a)} media {a.mean():+.2f} · mal={len(b)} media {b.mean():+.2f} · '
          f'dif ajustada {f.params["bien01"]:+.2f} (p={f.pvalues["bien01"]:.4f}) · MW p={p_mw:.4f} · esperado {esperado}')

# BASE: llegada a 6 pies en 1 s (muestra show+soft con pase y tiro)
D = pd.read_csv('/home/claude/ac2/show_bien_tiros.csv')
D['base_bien'] = D.llega.astype(int)
comp('BASE', D, 'base', 'base_bien')

# BLOQUEADOR: recupera a 6 pies en <=2 s (show over, excluidos los ya cerca)
O = pd.read_csv('/home/claude/ac2/oportunidades_show_over.csv')
O = O[(O.d_bloq_t1 > 6)].dropna(subset=['residuo','t_rec_s'])
O['bloq_bien'] = ((O.t_rec_s <= 2) & (O.censurado == 0)).astype(int)
comp('BLOQUEADOR', O, 'bloq', 'bloq_bien')

# AYUDAS: ayuda buena por lado
F = pd.read_csv('/home/claude/ac/factores_ayuda.csv')
for tipo in ['fuerte','debil']:
    d = F[F.tipo == tipo].dropna(subset=['residuo','buena']).copy()
    d['bien'] = d.buena.astype(int)
    comp(f'AYUDA {tipo.upper()}', d, tipo, 'bien')

# LAST: presencia (definición revisada)
L = pd.read_csv('/home/claude/ac/last_def.csv')
L['last_bien'] = L.last_v2.astype(bool).astype(int)
comp('LAST', L, 'last', 'last_bien', esperado='presente < ausente')

# REBOTE: ventaja >= +1 (muestra con pase)
R = pd.read_csv('/home/claude/ac2/rebote_por_rol.csv')
R['reb_bien'] = (R.ventaja_chk >= 1).astype(int)
R2 = R.dropna(subset=['def_reb']).copy()
a = R2[R2.reb_bien==1].def_reb; b = R2[R2.reb_bien==0].def_reb
f, n = ols(R2.assign(bien01=R2.reb_bien.astype(float)), 'def_reb', ['bien01','dist'])
print(f'REBOTE (n={n}): bien={len(a)} rebote {a.mean()*100:.1f}% · mal={len(b)} rebote {b.mean()*100:.1f}% · dif ajustada {f.params["bien01"]*100:+.1f} pp (p={f.pvalues["bien01"]:.4f}) · esperado bien > mal')
