"""Bola de nieve: cadena de ventajas en el bloqueo con show.

Eslabones (cada uno se prueba por separado, con errores agrupados por partido):
  0. Show roto: en la Fase 1 falla el defensor del balón o el del bloqueador.
  1. Ayuda forzada: algún defensor off ball (Next, Goalkeeper, Last, sin rol) se acerca a menos de
     AYUDA pies del manejador o del bloqueador entre el bloqueo y el pase fuera del 2c2.
  2. Llegada tarde: distancia del defensor más cercano al receptor del pase fuera, en la recepción.
  3. Toque de pintura y falta en la Fase 2.
  4. Puntos de la acción (primer tiro + tiros libres).

Uso:
    python cadena.py <carpeta_eventos> <carpeta_tracking> <shows_roles_fases.csv> <shows_roles_fases_fase2.csv>
"""
import json
import sys

import numpy as np
import pandas as pd

import estadistica as est
import marco_pipeline as mp

AYUDA = 6.0      # pies
PASO = 5         # muestrear el tracking cada 5 frames (0,2 s)


def lpm(d, y, cols):
    d = d.dropna(subset=[y] + cols)
    X = np.column_stack([np.ones(len(d))] + [d[c].values.astype(float) for c in cols])
    b, se, p = est.ols_cluster(d[y].values.astype(float), X, d.game.values)
    lo, hi = est.bootstrap_partidos(d, y, cols)
    return len(d), b[1:], lo, hi, p[1:]


def linea(nombre, d, y, x, escala=1.0, unidad='pp'):
    n, b, lo, hi, p = lpm(d, y, [x])
    f = 100 if unidad == 'pp' else 1
    print(f"  {nombre:<58} n={n:>3}  {f*b[0]*escala:+6.2f} {unidad} [IC {f*lo[0]*escala:+.2f}, {f*hi[0]*escala:+.2f}]  p={p[0]:.3f}")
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
            # pase fuera del 2c2: el que empieza en f2_ini
            pf = [x for x in passes.get(r.possession, []) if x['startFrame'] == int(r.f2_ini)]
            dist_rec = mp.espacio_recepcion(ev, pf[0]) if pf else None
            filas.append(dict(pick=r.pick, ayuda=ayuda, dist_recepcion=dist_rec))
    d = d.merge(pd.DataFrame(filas), on='pick')
    d['show_roto'] = ((d.t_bloq == 1) | (d.t_bal == 1)).astype(int)
    d['toque'] = d.f2_toque
    d['liberado'] = d.f2_liberado
    d['fracaso'] = 1 - d.f2_exito
    d['dist5'] = d.dist_recepcion / 5.0

    print(f'Jugadas con Fase 2: {len(d)} · show roto {int(d.show_roto.sum())} · ayuda {int(d.ayuda.sum())} · '
          f'distancia en la recepción conocida {int(d.dist_recepcion.notna().sum())} '
          f'(mediana {d.dist_recepcion.median():.1f} pies)\n')
    print('Eslabones:')
    res = [
        linea('0→1  show roto → ayuda forzada', d, 'ayuda', 'show_roto'),
        linea('1→2  ayuda forzada → distancia en la recepción (pies)', d, 'dist_recepcion', 'ayuda', unidad='pies'),
        linea('0→2  show roto → distancia en la recepción (pies)', d, 'dist_recepcion', 'show_roto', unidad='pies'),
        linea('2→3  +5 pies en la recepción → toque de pintura', d, 'toque', 'dist5'),
        linea('2→3  +5 pies en la recepción → tiro liberado', d, 'liberado', 'dist5'),
        linea('2→3  +5 pies en la recepción → fracaso F2 (toque o liberado)', d, 'fracaso', 'dist5'),
        linea('2→3  +5 pies en la recepción → falta', d, 'falta', 'dist5'),
        linea('2→4  +5 pies en la recepción → puntos', d, 'pts_total', 'dist5', unidad='pts'),
        linea('3→4  toque de pintura → puntos', d, 'pts_total', 'toque', unidad='pts'),
        linea('3→4  tiro liberado → puntos', d, 'pts_total', 'liberado', unidad='pts'),
        linea('3→4  fracaso F2 → puntos', d, 'pts_total', 'fracaso', unidad='pts'),
        linea('3→4  falta → puntos', d, 'pts_total', 'falta', unidad='pts'),
        linea('0→4  show roto → puntos (efecto total)', d, 'pts_total', 'show_roto', unidad='pts'),
    ]
    print('\nPuntos por acción según los eslabones que gana el ataque:')
    d['tarde'] = (d.dist_recepcion > d.dist_recepcion.median()).astype(int)
    d['n_ventajas'] = d.show_roto + d.ayuda + d.tarde + d.fracaso
    print(d.groupby('n_ventajas').agg(n=('pick', 'size'), puntos=('pts_total', 'mean'),
                                      falta=('falta', 'mean')).round(2).to_string())
    linea('Cada ventaja más del ataque → puntos', d, 'pts_total', 'n_ventajas', unidad='pts')
    pd.DataFrame(res).to_csv(csv.replace('.csv', '_cadena.csv'), index=False)
    d.to_csv(csv.replace('.csv', '_cadena_jugadas.csv'), index=False)


if __name__ == '__main__':
    main(*sys.argv[1:5])
