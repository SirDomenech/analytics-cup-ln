"""Fase 2 sin circularidad.

1. Consecuencias: puntos de la acción (primer tiro tras el bloqueo, antes de otro bloqueo) según
   haya toque de pintura y según falle cada rol.
2. Situación de partida: posición de cada rol en el pase fuera del 2c2 (inicio de la Fase 2),
   antes de que ocurra nada, y su relación con el toque de pintura.

Uso:
    python fase2_profundo.py <carpeta_eventos> <carpeta_tracking> <shows_roles_fases.csv>
"""
import json
import sys

import numpy as np
import pandas as pd

import estadistica as est
import marco_pipeline as mp

TAREAS = [('t2_bloq', 'Defensor del bloqueador'), ('t2_bal', 'Defensor del balón'), ('t2_next', 'Next'),
          ('t2_last', 'Last'), ('t2_gk', 'Goalkeeper'), ('t2_sin_rol', 'Sin rol')]


def puntos(ev, tiro_id):
    if not isinstance(tiro_id, str):
        return 0.0
    s = {x['id']: x for x in ev['shots']}[tiro_id]
    if not s['outcome']:
        return 0.0
    return 3.0 if s['three'] else 2.0


def situacion(P, pick, r, aro):
    """Medidas de posición en el inicio de la Fase 2 (en pies)."""
    H, S = pick['ballhandlerId'], pick['screenerId']
    out = {}
    g = lambda k: P.get(int(k)) if pd.notna(k) else None
    pSD, pS = P.get(pick['screenerDefId']), P.get(S)
    if pSD and pS:
        out['bloq_dist_bloqueador'] = mp.dist(pSD, pS)          # recuperación
    pBD, pH = P.get(pick['ballhandlerDefId']), P.get(H)
    if pBD and pH:
        out['bal_dist_manejador'] = mp.dist(pBD, pH)
    for rol, col, atac in [('next', 'next', 'next_atac'), ('gk', 'goalkeeper', 'gk_atac'), ('last', 'last', 'last_atac')]:
        pd_, pa = g(r[col]), g(r[atac])
        if pd_:
            out[f'{rol}_dist_aro'] = mp.dist(pd_, aro)
        if pd_ and pa:
            out[f'{rol}_dist_atacante'] = mp.dist(pd_, pa)
    # ¿hay alguien protegiendo el aro? defensor más cercano al aro
    defs = [P[k] for k in [pick['ballhandlerDefId'], pick['screenerDefId']] + [r[c] for c in ('next', 'goalkeeper', 'last', 'sin_rol')]
            if pd.notna(k) and int(k) in P]
    if defs:
        out['def_mas_cerca_aro'] = min(mp.dist(p, aro) for p in defs)
    return out


def consecuencias(ev, r):
    """Tiro, puntos esperados, falta y puntos de la acción (primer tiro + tiros libres desde la Fase 2)."""
    shots = {x['id']: x for x in ev['shots']}
    a, b = int(r.f2_ini), int(r.f2_fin_frame)
    f = dict(hay_tiro=0, xp=0.0, falta=0)
    if isinstance(r.get('tiro'), str):
        s = shots[r['tiro']]
        f['hay_tiro'] = 1
        if s['shotQuality'] is not None:
            f['xp'] = s['shotQuality'] / 100 * (3 if s['three'] else 2)
        f['falta'] = int(bool(s['fouled']))
    if any(x['possessionId'] == r.possession and a <= x['frame'] <= b + 25 for x in ev['fouls']):
        f['falta'] = 1
    tl = sum(1 for x in ev['free_throws'] if x['possessionId'] == r.possession and x['frame'] >= a and x['outcome'])
    f['pts_total'] = puntos(ev, r.get('tiro')) + tl
    return f


def prueba(df, y, x, escala=1.0, unidad='pp'):
    d = df.dropna(subset=[y, x])
    X = np.column_stack([np.ones(len(d)), d[x].values.astype(float)])
    b, se, p = est.ols_cluster(d[y].values.astype(float), X, d.game.values)
    lo, hi = est.bootstrap_partidos(d, y, [x])
    f = (100 if unidad == 'pp' else 1) * escala
    return f"{f*b[1]:+6.2f} {unidad} [IC {f*lo[0]:+.2f}, {f*hi[0]:+.2f}] p={p[1]:.3f}"


def main(ev_dir, tr_dir, csv):
    df = pd.read_csv(csv)
    df = df[df.roles_ok & df.f2_exito.notna()].copy()
    filas = []
    for g, dg in df.groupby('game'):
        g = str(g)
        ev = json.load(open(mp.buscar(ev_dir, f'{g}_dynamic_events*.json')))
        picks = {p['id']: p for p in ev['picks']}
        TR = mp.leer_tracking(mp.buscar(tr_dir, f'{g}_tracking_data*.jsonl.gz'), set(dg.f2_ini.astype(int)))
        for _, r in dg.iterrows():
            p = picks[r.pick]
            P = TR.get(int(r.f2_ini), {})
            f = dict(pick=r.pick, puntos=puntos(ev, r.get('tiro')))
            f.update(consecuencias(ev, r))
            if p['ballhandlerId'] in P:
                aro = ((1 if P[p['ballhandlerId']][0] >= 0 else -1) * mp.HOOP_X, 0.0)
                f.update(situacion(P, p, r, aro))
            filas.append(f)
    df = df.merge(pd.DataFrame(filas), on='pick')
    df['toque'] = df.f2_toque            # toque de pintura
    df['liberado'] = df.f2_liberado      # tiro liberado
    df['fracaso'] = 1 - df.f2_exito      # toque de pintura o tiro liberado

    print(f'===== 1. CONSECUENCIAS (n={len(df)}; fracaso {int(df.fracaso.sum())}: '
          f'toque {int(df.toque.sum())}, tiro liberado {int(df.liberado.sum())}) =====')
    for x, nombre in [('fracaso', 'Fracaso de la Fase 2'), ('toque', 'Toque de pintura'), ('liberado', 'Tiro liberado')]:
        print(f'{nombre}:')
        for y, u in [('pts_total', 'pts'), ('xp', 'pts'), ('falta', 'pp'), ('hay_tiro', 'pp')]:
            m0, m1 = df[df[x] == 0][y].mean(), df[df[x] == 1][y].mean()
            print(f'  {y:<10} {m0:.2f} → {m1:.2f}   {prueba(df, y, x, unidad=u)}')
    print('\nPuntos por acción según falle cada rol:')
    for col, nombre in TAREAS:
        d = df[df[col].notna()]
        print(f"  {nombre:<26} fallos={int(d[col].sum()):>3} | {d[d[col]==0].pts_total.mean():.2f} → "
              f"{d[d[col]==1].pts_total.mean():.2f} | {prueba(d, 'pts_total', col, unidad='pts')}")

    print('\n===== 2. SITUACIÓN AL EMPEZAR LA FASE 2 (pies): efecto de +5 pies en P(fracaso) =====')
    for m in ['bloq_dist_bloqueador', 'bal_dist_manejador', 'next_dist_atacante', 'next_dist_aro',
              'gk_dist_atacante', 'gk_dist_aro', 'last_dist_atacante', 'last_dist_aro', 'def_mas_cerca_aro']:
        if m not in df:
            continue
        d = df[df[m].notna()].copy()
        d['x'] = d[m] / 5.0
        print(f"  {m:<22} n={len(d):>3} mediana éxito {d[d.fracaso==0][m].median():5.1f} · fracaso "
              f"{d[d.fracaso==1][m].median():5.1f} | {prueba(d, 'fracaso', 'x')}")
    df.to_csv(csv.replace('.csv', '_fase2.csv'), index=False)
    return df


if __name__ == '__main__':
    main(*sys.argv[1:4])
