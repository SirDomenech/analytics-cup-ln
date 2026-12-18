"""Snowball: chain of advantages in the pick-and-roll with a show.

Links (each one is tested separately, with errors clustered by game):
  0. Broken show: in Phase 1 the ball defender or the screener's defender fails.
  1. Forced help: some off-ball defender (Next, Goalkeeper, Last, no role) gets within
     AYUDA feet of the ball handler or the screener between the screen and the pass out of the 2-on-2.
  2. Late arrival: distance of the closest defender to the receiver of the pass out, at the reception.
  3. Paint touch and foul in Phase 2.
  4. Points of the action (first shot + free throws).

Usage:
    python cadena.py <events_folder> <tracking_folder> <shows_roles_fases.csv> <shows_roles_fases_fase2.csv>
"""
import json
import sys

import numpy as np
import pandas as pd

import estadistica as est
import marco_pipeline as mp

AYUDA = 6.0      # feet
PASO = 5         # sample the tracking every 5 frames (0.2 s)


def lpm(d, y, cols):
    d = d.dropna(subset=[y] + cols)
    X = np.column_stack([np.ones(len(d))] + [d[c].values.astype(float) for c in cols])
    b, se, p = est.ols_cluster(d[y].values.astype(float), X, d.game.values)
    lo, hi = est.bootstrap_partidos(d, y, cols)
    return len(d), b[1:], lo, hi, p[1:]


def linea(nombre, d, y, x, escala=1.0, unidad='pp'):
    n, b, lo, hi, p = lpm(d, y, [x])
    f = 100 if unidad == 'pp' else 1
    print(f"  {nombre:<58} n={n:>3}  {f*b[0]*escala:+6.2f} {unidad} [CI {f*lo[0]*escala:+.2f}, {f*hi[0]*escala:+.2f}]  p={p[0]:.3f}")
    return dict(eslabon=nombre, n=n, efecto=f * b[0] * escala, ic_lo=f * lo[0] * escala,
                ic_hi=f * hi[0] * escala, p=p[0], unidad=unidad)


def main(ev_dir, tr_dir, csv, csv2):
    d = pd.read_csv(csv)
    d = d[d.roles_ok & d.f2_exito.notna()].copy()
    d = d.merge(pd.read_csv(csv2)[['pick', 'pts_total', 'falta']], on='pick')

    filas = []
    for g, dg in d.groupby('game'):
        g = str(g)
        ev = json.load(open(mp.buscar(ev_dir, f'{g}_dynamic_events*.json')))
        picks = {p['id']: p for p in ev['picks']}
        passes = {}
        for p in ev['passes']:
            passes.setdefault(p['possessionId'], []).append(p)
        frames = set()
        for _, r in dg.iterrows():
            frames.update(range(int(r.frame), int(r.f2_ini) + 1, PASO))
        TR = mp.leer_tracking(mp.buscar(tr_dir, f'{g}_tracking_data*.jsonl.gz'), frames)
        for _, r in dg.iterrows():
            p = picks[r.pick]
            H, S = p['ballhandlerId'], p['screenerId']
            off = [int(r[c]) for c in ('next', 'goalkeeper', 'last', 'sin_rol') if pd.notna(r[c])]
            ayuda = 0
            for f in range(int(r.frame), int(r.f2_ini) + 1, PASO):
                P = TR.get(f, {})
                if any(k in P and j in P and mp.dist(P[k], P[j]) < AYUDA for k in off for j in (H, S)):
                    ayuda = 1
                    break
            # pass out of the 2-on-2: the one that starts at f2_ini
            pf = [x for x in passes.get(r.possession, []) if x['startFrame'] == int(r.f2_ini)]
            dist_rec = mp.espacio_recepcion(ev, pf[0]) if pf else None
            filas.append(dict(pick=r.pick, ayuda=ayuda, dist_recepcion=dist_rec))
    d = d.merge(pd.DataFrame(filas), on='pick')
    d['show_roto'] = ((d.t_bloq == 1) | (d.t_bal == 1)).astype(int)
    d['toque'] = d.f2_toque
    d['liberado'] = d.f2_liberado
    d['fracaso'] = 1 - d.f2_exito
    d['dist5'] = d.dist_recepcion / 5.0

    print(f'Actions with Phase 2: {len(d)} · broken show {int(d.show_roto.sum())} · help {int(d.ayuda.sum())} · '
          f'distance at reception known {int(d.dist_recepcion.notna().sum())} '
          f'(median {d.dist_recepcion.median():.1f} feet)\n')
    print('Links:')
    res = [
        linea('0→1  broken show → forced help', d, 'ayuda', 'show_roto'),
        linea('1→2  forced help → distance at reception (feet)', d, 'dist_recepcion', 'ayuda', unidad='feet'),
        linea('0→2  broken show → distance at reception (feet)', d, 'dist_recepcion', 'show_roto', unidad='feet'),
        linea('2→3  +5 feet at reception → paint touch', d, 'toque', 'dist5'),
        linea('2→3  +5 feet at reception → open shot', d, 'liberado', 'dist5'),
        linea('2→3  +5 feet at reception → Phase 2 failure (touch or open)', d, 'fracaso', 'dist5'),
        linea('2→3  +5 feet at reception → foul', d, 'falta', 'dist5'),
        linea('2→4  +5 feet at reception → points', d, 'pts_total', 'dist5', unidad='pts'),
        linea('3→4  paint touch → points', d, 'pts_total', 'toque', unidad='pts'),
        linea('3→4  open shot → points', d, 'pts_total', 'liberado', unidad='pts'),
        linea('3→4  Phase 2 failure → points', d, 'pts_total', 'fracaso', unidad='pts'),
        linea('3→4  foul → points', d, 'pts_total', 'falta', unidad='pts'),
        linea('0→4  broken show → points (total effect)', d, 'pts_total', 'show_roto', unidad='pts'),
    ]
    print('\nPoints per action by the links the offence wins:')
    d['tarde'] = (d.dist_recepcion > d.dist_recepcion.median()).astype(int)
    d['n_ventajas'] = d.show_roto + d.ayuda + d.tarde + d.fracaso
    print(d.groupby('n_ventajas').agg(n=('pick', 'size'), puntos=('pts_total', 'mean'),
                                      falta=('falta', 'mean')).round(2).to_string())
    linea('Each additional offensive advantage → points', d, 'pts_total', 'n_ventajas', unidad='pts')
    pd.DataFrame(res).to_csv(csv.replace('.csv', '_cadena.csv'), index=False)
    d.to_csv(csv.replace('.csv', '_cadena_jugadas.csv'), index=False)


if __name__ == '__main__':
    main(*sys.argv[1:5])
