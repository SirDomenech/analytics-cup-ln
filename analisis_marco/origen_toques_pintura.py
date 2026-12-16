"""Origen de los toques de pintura de la Fase 2 en los que no falla ningún rol.

Uso:
    python origen_toques_pintura.py <carpeta_eventos> <shows_roles_fases.csv>
"""
import collections
import json
import sys

import pandas as pd

import marco_pipeline as mp

ROLES = ['t2_bloq', 't2_bal', 't2_next', 't2_last', 't2_gk', 't2_sin_rol']


def primer_toque_pintura(ev, poss, a, b):
    """Primer toque del ataque que pasa por la pintura en la ventana [a, b], o un pase recibido dentro."""
    cands = []
    for t in ev['touches']:
        if t['possessionId'] == poss and a <= t['startFrame'] <= b and mp.PINTURA & set(t.get('regionsIn') or []):
            empieza_dentro = bool(mp.PINTURA & set((t.get('regionsIn') or [])[:1]))
            modo = 'recibe dentro' if empieza_dentro else ('entra botando' if (t.get('numDribbles') or 0) > 0
                                                          else 'entra sin botar')
            cands.append((t['startFrame'], t['playerId'], modo))
    return min(cands) if cands else None


def pase_previo(ev, poss, jugador, frame):
    """Último pase completado a `jugador` que llega antes de `frame`."""
    ps = [p for p in ev['passes'] if p['possessionId'] == poss and p['complete']
          and p['receiverId'] == jugador and p['endFrame'] <= frame + 2]
    return max(ps, key=lambda p: p['endFrame']) if ps else None


def main(ev_dir, csv):
    d = pd.read_csv(csv)
    d = d[d.f2_exito.notna() & (d.f2_exito == 0)]
    d = d[d[ROLES].fillna(0).sum(axis=1) == 0]
    print(f'Toques de pintura sin rol que falle: {len(d)}\n')

    filas = []
    for g, dg in d.groupby('game'):
        ev = json.load(open(mp.buscar(ev_dir, f'{g}_dynamic_events*.json')))
        picks = {p['id']: p for p in ev['picks']}
        for _, r in dg.iterrows():
            p = picks[r.pick]
            tq = primer_toque_pintura(ev, r.possession, int(r.f2_ini), int(r.f2_fin_frame))
            if tq is None:
                filas.append(dict(pick=r.pick, quien='sin toque localizado'))
                continue
            fr, j, modo = tq
            rol = {p['ballhandlerId']: 'manejador', p['screenerId']: 'bloqueador'}
            for col, nombre in [('next_atac', 'atacante del Next'), ('gk_atac', 'atacante del Goalkeeper'),
                                ('last_atac', 'atacante del Last'), ('sin_rol_atac', 'atacante sin rol')]:
                if pd.notna(r[col]):
                    rol.setdefault(int(r[col]), nombre)
            pp = pase_previo(ev, r.possession, j, fr)
            filas.append(dict(pick=r.pick, quien=rol.get(j, 'otro'), modo=modo,
                              pase_desde=pp['passerRegion'] if pp else None,
                              sin_next=bool(r.sin_next)))
    o = pd.DataFrame(filas)
    print('Quién toca la pintura:')
    print(o.quien.value_counts().to_string(), '\n')
    print('Cómo:')
    print(o.modo.value_counts().to_string(), '\n')
    print('Quién × cómo:')
    print(pd.crosstab(o.quien, o.modo).to_string(), '\n')
    print('Jugadas sin Next:', int(o.sin_next.sum()))
    print('Región desde la que llega el pase previo (si lo hay):')
    print(o.pase_desde.value_counts(dropna=False).to_string())
    return o


if __name__ == '__main__':
    main(*sys.argv[1:3])
