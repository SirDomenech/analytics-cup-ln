"""Phase 2 without circularity.

1. Consequences: points of the action (first shot after the screen, before another screen) depending on
   whether there is a paint touch and on which role fails.
2. Starting situation: position of each role at the pass out of the 2-on-2 (start of Phase 2),
   before anything happens, and its relationship with the paint touch.

Usage:
    python fase2_profundo.py <events_folder> <tracking_folder> <shows_roles_fases.csv>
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
    """Position measures at the start of Phase 2 (in feet)."""
    H, S = pick['ballhandlerId'], pick['screenerId']
    out = {}
    g = lambda k: P.get(int(k)) if pd.notna(k) else None
    pSD, pS = P.get(pick['screenerDefId']), P.get(S)
    if pSD and pS:
        out['bloq_dist_bloqueador'] = mp.dist(pSD, pS)          # recovery
    pBD, pH = P.get(pick['ballhandlerDefId']), P.get(H)
    if pBD and pH:
        out['bal_dist_manejador'] = mp.dist(pBD, pH)
    for rol, col, atac in [('next', 'next', 'next_atac'), ('gk', 'goalkeeper', 'gk_atac'), ('last', 'last', 'last_atac')]:
        pd_, pa = g(r[col]), g(r[atac])
        if pd_:
            out[f'{rol}_dist_aro'] = mp.dist(pd_, aro)
        if pd_ and pa:
            out[f'{rol}_dist_atacante'] = mp.dist(pd_, pa)
    # is anyone protecting the hoop? defender closest to the hoop
    defs = [P[k] for k in [pick['ballhandlerDefId'], pick['screenerDefId']] + [r[c] for c in ('next', 'goalkeeper', 'last', 'sin_rol')]
            if pd.notna(k) and int(k) in P]
    if defs:
        out['def_mas_cerca_aro'] = min(mp.dist(p, aro) for p in defs)
    return out


def consecuencias(ev, r):
    """Shot, expected points, foul and points of the action (first shot + free throws from Phase 2)."""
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
    df['toque'] = df.f2_toque            # paint touch
    df['liberado'] = df.f2_liberado      # open shot
    df['fracaso'] = 1 - df.f2_exito      # paint touch or open shot

    print(f'===== 1. CONSEQUENCES (n={len(df)}; failure {int(df.fracaso.sum())}: '
          f'touch {int(df.toque.sum())}, open shot {int(df.liberado.sum())}) =====')
    for x, nombre in [('fracaso', 'Phase 2 failure'), ('toque', 'Paint touch'), ('liberado', 'Open shot')]:
        print(f'{nombre}:')
        for y, u in [('pts_total', 'pts'), ('xp', 'pts'), ('falta', 'pp'), ('hay_tiro', 'pp')]:
            m0, m1 = df[df[x] == 0][y].mean(), df[df[x] == 1][y].mean()
            print(f'  {y:<10} {m0:.2f} → {m1:.2f}   {prueba(df, y, x, unidad=u)}')
    print('\nPoints per action by the role that fails:')
    for col, nombre in TAREAS:
        d = df[df[col].notna()]
        print(f"  {nombre:<26} failures={int(d[col].sum()):>3} | {d[d[col]==0].pts_total.mean():.2f} → "
              f"{d[d[col]==1].pts_total.mean():.2f} | {prueba(d, 'pts_total', col, unidad='pts')}")

    print('\n===== 2. SITUATION AT THE START OF PHASE 2 (feet): effect of +5 feet on P(failure) =====')
    for m in ['bloq_dist_bloqueador', 'bal_dist_manejador', 'next_dist_atacante', 'next_dist_aro',
              'gk_dist_atacante', 'gk_dist_aro', 'last_dist_atacante', 'last_dist_aro', 'def_mas_cerca_aro']:
        if m not in df:
            continue
        d = df[df[m].notna()].copy()
        d['x'] = d[m] / 5.0
        print(f"  {m:<22} n={len(d):>3} median success {d[d.fracaso==0][m].median():5.1f} · failure "
              f"{d[d.fracaso==1][m].median():5.1f} | {prueba(d, 'fracaso', 'x')}")
    df.to_csv(csv.replace('.csv', '_fase2.csv'), index=False)
    return df


if __name__ == '__main__':
    main(*sys.argv[1:4])
