"""PoA (points of attack): how many points each type of advantage adds for the offence in the pick-and-roll with a show.

Coefficient of each advantage: ridge regression of the points of the action on the advantages won by
the offence (0/1 indicators, not counting the outcome). The penalty is chosen by
leave-one-game-out cross-validation; the intervals come from resampling games.
PoA of an action = sum of the coefficients of its advantages.

Usage: py -3.11 poa.py <ev_dir> <shows_roles_fases.csv> <out_dir>
"""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd

import marco_pipeline as mp

ROL = {'bloq': 'Defensor del bloqueador', 'bal': 'Defensor del balón', 'next': 'Next', 'last': 'Last',
       'gk': 'Goalkeeper', 'sin_rol': 'Sin rol'}
OBJETIVO = os.environ.get('POA_OBJETIVO', 'xp')   # 'pts' (puntos reales) o 'xp' (puntos esperados)
LAMBDAS = [0, 1, 2, 5, 10, 20, 50, 100]
N_BOOT, SEMILLA = 2000, 2026


def puntos(ev_dir, d):
    ev = {}
    for f in glob.glob(os.path.join(ev_dir, '**', '*dynamic_events*.json'), recursive=True):
        ev[int(os.path.basename(f).split('_')[0])] = json.load(open(f, encoding='utf-8'))
    out = []
    for _, r in d.iterrows():
        E = ev[r.game]
        p = 0
        if isinstance(r.tiro, str):
            s = next(x for x in E['shots'] if x['id'] == r.tiro)
            valor = 3 if s['three'] else 2
            if OBJETIVO == 'xp' and s['shotQuality'] is not None:
                p = s['shotQuality'] / 100 * valor   # puntos esperados del tiro: quita el azar de meter o fallar
            else:
                p = valor if s['outcome'] else 0
        p += sum(1 for x in E['free_throws'] if x['possessionId'] == r.possession
                 and x['frame'] >= r.frame and x['outcome'])
        out.append(p)
    return np.array(out, float)


def ridge(X, y, lam):
    """Ridge with an unpenalised intercept."""
    mx, my = X.mean(0), y.mean()
    Xc = X - mx
    b = np.linalg.solve(Xc.T @ Xc + lam * np.eye(X.shape[1]), Xc.T @ (y - my))
    return my - mx @ b, b


def cv_partido(X, y, g, ajuste):
    """Mean squared error leaving one game out."""
    err = []
    for k in np.unique(g):
        tr, te = g != k, g == k
        a, b = ajuste(X[tr], y[tr])
        err.append(((y[te] - a - X[te] @ b) ** 2).sum())
    return sum(err) / len(y)


def main(ev_dir, csv, out_dir):
    d = pd.read_csv(csv)
    d = d[d.roles_ok == True].reset_index(drop=True)
    d['pts'] = puntos(ev_dir, d)
    # Advantages of each action (without the outcome), as (role, reason); each type counts once per action
    seq = d.secuencia.map(lambda s: {(r, m) for _, r, m in json.loads(s) if not mp.es_desenlace(m)})
    tipos = sorted({t for s in seq for t in s}, key=lambda t: (list(ROL).index(t[0]), t[1]))
    X = np.array([[int(t in s) for t in tipos] for s in seq], float)
    y, g = d.pts.values, d.game.values

    # Penalty by leave-one-game-out cross-validation
    cvs = {lam: cv_partido(X, y, g, lambda A, b, l=lam: ridge(A, b, l)) for lam in LAMBDAS}
    lam = min(cvs, key=cvs.get)
    a, coef = ridge(X, y, lam)

    # Comparison: only the mean, and counting advantages
    nv = X.sum(1, keepdims=True)
    cv_media = cv_partido(np.zeros((len(y), 0)), y, g, lambda A, b: (b.mean(), np.zeros(0)))
    cv_cuenta = cv_partido(nv, y, g, lambda A, b: ridge(A, b, 0))

    # Intervals: resampling games
    rng = np.random.default_rng(SEMILLA)
    partidos = np.unique(g)
    boot = []
    for _ in range(N_BOOT):
        idx = np.concatenate([np.where(g == k)[0] for k in rng.choice(partidos, len(partidos))])
        boot.append(ridge(X[idx], y[idx], lam)[1])
    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)

    tab = pd.DataFrame(dict(rol=[ROL[r] for r, _ in tipos], ventaja=[m for _, m in tipos],
                            n=X.sum(0).astype(int), poa=coef, ic_lo=lo, ic_hi=hi))
    tab['poa_total'] = tab.n * tab.poa
    tab = tab.sort_values('poa', ascending=False)

    d['poa'] = X @ coef
    n = len(d)
    rol = tab.groupby('rol').agg(ventajas=('n', 'sum'), poa_total=('poa_total', 'sum'))
    rol['poa_por_100'] = 100 * rol.poa_total / n
    rol = rol.sort_values('poa_por_100', ascending=False)

    print(f'Objetivo: {OBJETIVO}')
    print(f'Actions: {n} · mean points {y.mean():.2f} · intercept (action without advantages) {a:.2f}')
    print(f'Penalty chosen by cross-validation: lambda = {lam}')
    print(f'Prediction error, held-out game: mean {cv_media:.3f} · counting advantages {cv_cuenta:.3f} · '
          f'PoA {cvs[lam]:.3f}')
    print('\nPoA by type of advantage (points it adds to the action):')
    for _, r in tab.iterrows():
        print(f"  {r.rol:24s} {r.ventaja:62s} n={r.n:>3} | {r.poa:+.2f} [CI {r.ic_lo:+.2f}, {r.ic_hi:+.2f}]")
    print('\nPoA conceded per role, per 100 picks with a show:')
    for k, r in rol.iterrows():
        print(f'  {k:24s} advantages={int(r.ventajas):>3} | {r.poa_por_100:+.1f} pts')
    print(f"\nMean PoA per action: {d.poa.mean():.2f} · with failure {d[d.fracaso_accion == 1].poa.mean():.2f} · "
          f"without failure {d[d.fracaso_accion == 0].poa.mean():.2f}")
    print(f"PoA–points correlation: {np.corrcoef(d.poa, y)[0, 1]:.2f}")

    suf = '' if OBJETIVO == 'xp' else '_pts'
    tab.to_csv(os.path.join(out_dir, f'poa_coeficientes{suf}.csv'), index=False)
    d[['game', 'pick', 'poa', 'pts']].to_csv(os.path.join(out_dir, f'poa_acciones{suf}.csv'), index=False)


if __name__ == '__main__':
    main(*sys.argv[1:4])
