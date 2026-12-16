"""Pruebas estadísticas: ¿fallar la tarea de cada rol se asocia a menos éxito defensivo en la fase?

Modelo: probabilidad lineal, éxito de la fase ~ fallo del rol (0/1).
- Coeficiente = diferencia de éxito entre fallar y cumplir, en puntos porcentuales.
- Errores agrupados por partido (CR1), p-valor con t de G-1 grados de libertad (G = 10 partidos).
- Intervalo del 95 % por remuestreo de partidos (2.000 repeticiones).
- Modelo conjunto: todas las tareas no circulares de la fase a la vez.

Uso:
    python estadistica.py <shows_roles_fases.csv>
"""
import sys

import numpy as np
import pandas as pd
from scipy import stats

RNG = np.random.default_rng(2026)
B = 2000

FASE1 = [  # (columna, nombre, circular)
    ('t_bloq', 'Defensor del bloqueador', False),
    ('t_bal', 'Defensor del balón', False),
    ('t_next', 'Next (completo)', True),
    ('t_next_esquina', 'Next: pase directo a la esquina', False),
    ('t_last', 'Last', False),
    ('t_gk', 'Goalkeeper', False),
]
FASE2 = [
    ('t2_bloq', 'Defensor del bloqueador (completo)', True),
    ('t2_bloq_recup', 'Defensor del bloqueador: recuperación', False),
    ('t2_bal', 'Defensor del balón', True),
    ('t2_next', 'Next', True),
    ('t2_last', 'Last', True),
    ('t2_gk', 'Goalkeeper (completo)', True),
    ('t2_gk_esquina', 'Goalkeeper: 1c1 en la esquina', False),
    ('t2_sin_rol', 'Sin rol', True),
]


def ols_cluster(y, X, g):
    """OLS con errores agrupados CR1. Devuelve coeficientes, errores y p-valores (t con G-1 gl)."""
    XtX_inv = np.linalg.pinv(X.T @ X)
    beta = XtX_inv @ X.T @ y
    u = y - X @ beta
    grupos = np.unique(g)
    G, n, k = len(grupos), len(y), X.shape[1]
    meat = np.zeros((k, k))
    for c in grupos:
        m = g == c
        s = X[m].T @ u[m]
        meat += np.outer(s, s)
    corr = G / (G - 1) * (n - 1) / (n - k)
    V = corr * XtX_inv @ meat @ XtX_inv
    se = np.sqrt(np.clip(np.diag(V), 0, None))
    with np.errstate(divide='ignore', invalid='ignore'):
        t = beta / se
    p = 2 * stats.t.sf(np.abs(t), G - 1)
    return beta, se, p


def bootstrap_partidos(df, y, cols):
    """IC 95 % de los coeficientes remuestreando partidos."""
    juegos = df.game.unique()
    por_juego = {j: df[df.game == j] for j in juegos}
    res = []
    for _ in range(B):
        m = pd.concat([por_juego[j] for j in RNG.choice(juegos, len(juegos))])
        X = np.column_stack([np.ones(len(m))] + [m[c].values for c in cols])
        if np.linalg.matrix_rank(X) < X.shape[1]:
            continue
        res.append(np.linalg.lstsq(X, m[y].values, rcond=None)[0][1:])
    res = np.array(res)
    return np.percentile(res, [2.5, 97.5], axis=0)


def una_tarea(df, y, col):
    d = df[df[col].notna()]
    X = np.column_stack([np.ones(len(d)), d[col].values])
    b, se, p = ols_cluster(d[y].values.astype(float), X, d.game.values)
    lo, hi = bootstrap_partidos(d, y, [col])
    return dict(n=len(d), fallos=int(d[col].sum()),
                exito_cumple=d.loc[d[col] == 0, y].mean(), exito_falla=d.loc[d[col] == 1, y].mean(),
                dif=b[1], ic_lo=lo[0], ic_hi=hi[0], p=p[1])


def conjunto(df, y, cols):
    d = df.dropna(subset=cols)
    X = np.column_stack([np.ones(len(d))] + [d[c].values for c in cols])
    b, se, p = ols_cluster(d[y].values.astype(float), X, d.game.values)
    lo, hi = bootstrap_partidos(d, y, cols)
    return pd.DataFrame(dict(tarea=cols, dif=b[1:], ic_lo=lo, ic_hi=hi, p=p[1:])), len(d)


def fmt(r):
    return (f"n={r['n']:>3} fallos={r['fallos']:>3} | éxito {100*r['exito_cumple']:4.0f}% → {100*r['exito_falla']:4.0f}% | "
            f"dif {100*r['dif']:+5.1f} pp [IC {100*r['ic_lo']:+.1f}, {100*r['ic_hi']:+.1f}] p={r['p']:.3f}")


def main(csv):
    df = pd.read_csv(csv)
    df = df[df.roles_ok]
    for fase, y, tareas, base in [('FASE 1', 'f1_exito', FASE1, df),
                                  ('FASE 2', 'f2_exito', FASE2, df[df.f2_exito.notna()])]:
        print(f'\n===== {fase} (éxito medio {100*base[y].mean():.0f} %, n={len(base)}) =====')
        filas = []
        for col, nombre, circ in tareas:
            r = una_tarea(base, y, col)
            r.update(tarea=nombre, col=col, circular=circ)
            filas.append(r)
            print(f"{nombre:<42}{' (circular)' if circ else '':<12} {fmt(r)}")
        no_circ = [c for c, _, circ in tareas if not circ]
        tabla, n = conjunto(base, y, no_circ)
        print(f'\nModelo conjunto (tareas no circulares, n={n}):')
        for _, r in tabla.iterrows():
            print(f"  {r.tarea:<18} dif {100*r.dif:+5.1f} pp [IC {100*r.ic_lo:+.1f}, {100*r.ic_hi:+.1f}] p={r.p:.3f}")


if __name__ == '__main__':
    main(sys.argv[1])
