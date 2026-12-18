"""What the SkillCorner labels used by the framework measure: contestLevel, blowby and shotQuality.

For each shot and each drive, own measures are computed from the tracking and compared with the label.
Usage: py -3.11 etiquetas.py <ev_dir> <trk_dir> <out_dir>
"""
import glob
import json
import math
import os
import sys

import numpy as np
import pandas as pd

import marco_pipeline as mp

ANTES = 12          # frames (~0,5 s) antes del tiro para medir si el defensor llega cerrando
CERCA = 6.0         # pies


def equipos(ev):
    """playerId → teamId from the matchups and the shots."""
    t = {}
    for m in ev['matchups']:
        for k_p, k_t in (('defPlayerId', 'defTeamId'), ('offPlayerId', 'offTeamId')):
            if m.get(k_p) is not None and m.get(k_t) is not None:
                t[m[k_p]] = m[k_t]
    for s in ev['shots']:
        t.setdefault(s['shooterId'], s['offTeamId'])
    for d in ev['drives']:
        t.setdefault(d['ballhandlerId'], d['offTeamId'])
        if d.get('ballhandlerDefId') is not None:
            t.setdefault(d['ballhandlerDefId'], d['defTeamId'])
    return t


def aro(x):
    return (math.copysign(mp.HOOP_X, x), 0.0)


def medidas_tiro(s, TR, eq):
    f, S = s['startFrame'], s['shooterId']
    P, P0 = TR.get(f), TR.get(f - ANTES)
    if not P or S not in P:
        return None
    ps = P[S]
    A = aro(ps[0])
    defs = [p for p in P if p != 'ball' and eq.get(p) == s['defTeamId']]
    if not defs:
        return None
    dd = {p: mp.dist(P[p], ps) for p in defs}
    c = min(dd, key=dd.get)
    # Is the closest defender between the shooter and the hoop? cosine of the hoop-shooter-defender angle
    va, vd = (A[0] - ps[0], A[1] - ps[1]), (P[c][0] - ps[0], P[c][1] - ps[1])
    na, nd = math.hypot(*va), math.hypot(*vd)
    cos = (va[0] * vd[0] + va[1] * vd[1]) / (na * nd) if na and nd else 0.0
    cierre = None
    if P0 and c in P0 and S in P0:
        cierre = (mp.dist(P0[c], P0[S]) - dd[c]) / (ANTES / 25)   # pies/s que se acerca (positivo = cerrando)
    return dict(d_def=dd[c], cierre=cierre, delante=cos, n_cerca=sum(v < CERCA for v in dd.values()),
                mismo_def=int(c == s['closestDefId']))


def medidas_drive(d, TR):
    a, b = d['startFrame'], d['endFrame']
    H, D = d['ballhandlerId'], d.get('ballhandlerDefId')
    Pa, Pb = TR.get(a), TR.get(b)
    if not Pa or not Pb or D is None or any(k not in P for P in (Pa, Pb) for k in (H, D)):
        return None
    A = aro(Pa[H][0])
    # Advantage towards the hoop: how much closer to the hoop the ball handler is than his defender (positive = he has left him behind)
    ventaja = lambda P: mp.dist(P[D], A) - mp.dist(P[H], A)
    return dict(sep_ini=mp.dist(Pa[H], Pa[D]), sep_fin=mp.dist(Pb[H], Pb[D]),
                ventaja_ini=ventaja(Pa), ventaja_fin=ventaja(Pb), dur=(b - a) / 25)


def main(ev_dir, trk_dir, out_dir):
    tiros, drives = [], []
    for f in sorted(glob.glob(os.path.join(ev_dir, '**', '*dynamic_events*.json'), recursive=True)):
        ev = json.load(open(f, encoding='utf-8'))
        g = int(os.path.basename(f).split('_')[0])
        trk = mp.buscar(trk_dir, f'{g}_tracking_data*.jsonl.gz')
        eq = equipos(ev)
        frames = set()
        for s in ev['shots']:
            frames.update((s['startFrame'], s['startFrame'] - ANTES))
        for d in ev['drives']:
            frames.update((d['startFrame'], d['endFrame']))
        TR = mp.leer_tracking(trk, frames)
        for s in ev['shots']:
            m = medidas_tiro(s, TR, eq)
            if m:
                tiros.append(dict(game=g, id=s['id'], nivel=s['contestLevel'], dist_sc=s['closestDefDist'],
                                  calidad=s['shotQuality'], distancia=s['distance'], triple=int(s['three']),
                                  cys=int(bool(s['catchAndShoot'])), tipo=s['complexShotType'],
                                  pintura=int(bool(s['createdFromPaint'])), botes=s['dribblesBefore'],
                                  mete=int(bool(s['outcome'])), **m))
        for d in ev['drives']:
            m = medidas_drive(d, TR)
            if m:
                drives.append(dict(game=g, id=d['id'], blowby=int(bool(d['blowby'])), categoria=d['category'],
                                   final=d['endType'], **m))
        print(f'{g}: {len(ev["shots"])} tiros, {len(ev["drives"])} penetraciones', flush=True)
    t, d = pd.DataFrame(tiros), pd.DataFrame(drives)
    t.to_csv(os.path.join(out_dir, 'etiquetas_tiros.csv'), index=False)
    d.to_csv(os.path.join(out_dir, 'etiquetas_drives.csv'), index=False)


if __name__ == '__main__':
    main(*sys.argv[1:4])
