"""Defensive rebound after the screen: DRB% of show vs the other coverages (Annex A of marco_teorico.md).

Only the action after each screen: the first shot after the screen, without a foul, that ends missed and with a
recorded rebound. Same screen → shot link used by marco_pipeline.py (primer_tiro).

DRB%  = defensive rebounds / (defensive rebounds + offensive rebounds)
ORB%  = 1 - DRB%
95 % intervals by resampling games (2,000 repetitions), as in the rest of the framework.
Distance bands are descriptive only (no adjustment).

Usage:
    python rebote_show.py <events_folder> <output_folder>
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marco_pipeline import GAMES, buscar, linea_tiempo, primer_tiro  # noqa: E402
import json  # noqa: E402

MIN_TIROS = 15          # minimum missed shots per group to report a figure
REPS = 2000
ARO_X = -40.76          # aro en coordenadas normalizadas (ataque hacia x negativo), como en marco_pipeline


def distancia_tiro(sh):
    if sh.get('distance') is not None:
        return float(sh['distance'])
    if sh.get('location') is None:
        return None
    x, y = sh['location']
    return float(np.hypot(x - ARO_X, y))


def tramo(sh):
    if sh.get('three'):
        return 'triple'
    d = distancia_tiro(sh)
    if d is None:
        return 'sin dato de posición'
    if d < 10:
        return 'cerca (<10 pies)'
    if d < 22:
        return 'media (10-22 pies)'
    return 'media-larga (>22 pies)'


def filas_partido(g, ev_dir):
    ev = json.load(open(buscar(ev_dir, f'{g}_dynamic_events*.json')))
    rebotes_por_tiro = {}
    for r in ev['rebounds']:
        if r.get('shotId') and r.get('rebounded'):
            rebotes_por_tiro.setdefault(r['shotId'], []).append(r)
    filas = []
    for pick in ev['picks']:
        tl = linea_tiempo(ev, pick['possessionId'])
        tiro = primer_tiro(pick, tl)
        if tiro is None:
            continue
        cobertura = 'show' if pick['scrDefType'] == 'show' else 'resto'
        base = dict(game=g, pick=pick['id'], cobertura=cobertura, scrDefType=pick['scrDefType'],
                    tiro=tiro['id'], tramo=tramo(tiro), locationType=pick.get('locationType'))
        if tiro['outcome']:
            filas.append({**base, 'estado': 'canasta'})
            continue
        if tiro.get('fouled'):
            filas.append({**base, 'estado': 'falta'})
            continue
        regs = rebotes_por_tiro.get(tiro['id'], [])
        if not regs:
            filas.append({**base, 'estado': 'sin rebote registrado'})
            continue
        r = regs[0]
        def_team = tiro['defTeamId']
        defensivo = bool(r.get('defensive')) or r.get('teamId') == def_team
        filas.append({**base, 'estado': 'rebote defensivo' if defensivo else 'rebote ofensivo'})
    return filas


def drb(df):
    dr = (df['estado'] == 'rebote defensivo').sum()
    orr = (df['estado'] == 'rebote ofensivo').sum()
    n = dr + orr
    return (dr / n if n else np.nan), int(n)


def intervalo(df_show, df_resto, rng):
    partidos = sorted(set(df_show['game']) | set(df_resto['game']))
    difs = []
    for _ in range(REPS):
        muestra = rng.choice(partidos, size=len(partidos), replace=True)
        s = pd.concat([df_show[df_show.game == g] for g in muestra])
        o = pd.concat([df_resto[df_resto.game == g] for g in muestra])
        a, na = drb(s)
        b, nb = drb(o)
        if na and nb and na >= 1 and nb >= 1:
            difs.append(a - b)
    difs = np.array(difs)
    return np.nanpercentile(difs, [2.5, 97.5]) if len(difs) else (np.nan, np.nan)


def main(ev_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    filas = []
    for g in GAMES:
        filas += filas_partido(g, ev_dir)
    df = pd.DataFrame(filas)
    df.to_csv(os.path.join(out_dir, 'rebote_show_acciones.csv'), index=False)

    # Only missed shots with a recorded rebound (denominator of the DRB%)
    base = df[df.estado.isin(['rebote defensivo', 'rebote ofensivo'])]
    show = base[base.cobertura == 'show']
    resto = base[base.cobertura == 'resto']

    rng = np.random.default_rng(2026)
    lineas = []
    for nombre, grupo in [('Show', show), ('Resto de coberturas', resto)]:
        valor, n = drb(grupo)
        lineas.append(dict(grupo=nombre, DRB_pct=round(valor * 100, 1) if n else None,
                           ORB_pct=round((1 - valor) * 100, 1) if n else None,
                           tiros_fallados=n, partidos=grupo.game.nunique()))
    d_show, _ = drb(show)
    d_resto, _ = drb(resto)
    ic_lo, ic_hi = intervalo(show, resto, rng)
    resumen = pd.DataFrame(lineas)
    resumen.loc[len(resumen)] = dict(grupo='Diferencia show − resto (pp) [IC 95 %]',
                                     DRB_pct=round((d_show - d_resto) * 100, 1),
                                     ORB_pct=f'[{ic_lo * 100:+.1f}; {ic_hi * 100:+.1f}]',
                                     tiros_fallados=None, partidos=None)
    resumen.to_csv(os.path.join(out_dir, 'rebote_show_resumen.csv'), index=False)

    # Distance bands (descriptive, no adjustment)
    tramos = []
    for t in sorted(base.tramo.unique()):
        for nombre, grupo in [('show', show), ('resto', resto)]:
            sub = grupo[grupo.tramo == t]
            valor, n = drb(sub)
            tramos.append(dict(tramo=t, cobertura=nombre, DRB_pct=round(valor * 100, 1) if n >= MIN_TIROS else None,
                               tiros_fallados=n, aviso='' if n >= MIN_TIROS else f'menos de {MIN_TIROS} tiros'))
    pd.DataFrame(tramos).to_csv(os.path.join(out_dir, 'rebote_show_por_tramo.csv'), index=False)

    # Sample funnel: why an action does not enter the DRB%
    embudo = df.groupby(['cobertura', 'estado']).size().unstack(fill_value=0)
    embudo.to_csv(os.path.join(out_dir, 'rebote_show_embudo.csv'))

    print(resumen.to_string(index=False))
    print()
    print(pd.DataFrame(tramos).to_string(index=False))
    print()
    print(embudo.to_string())


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
