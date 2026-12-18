"""Annex B: DRB% of show vs the rest, comparing within the same type of screen.

Screen type = locationType of the screen (middle, wing, stepUp).
Standardised comparison: the DRB% of the rest is recomputed with the weight of each type that show has,
so the difference does not come from each coverage being used on different screens.
Same sample as Annex A (first shot after the screen, without a foul, with a recorded rebound).
Intervals: resampling games (2,000 repetitions).

Usage:
    python rebote_tipo.py <events_folder> <output_folder>
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marco_pipeline import GAMES  # noqa: E402
from rebote_show import filas_partido, drb, MIN_TIROS, REPS  # noqa: E402

TIPOS = ['middle', 'wing', 'stepUp']


def estandarizado(show, resto):
    """DRB% of the rest with the type weights of show. Returns (drb_show, drb_rest_std, table by type)."""
    filas, pesos = [], {}
    total_show = len(show)
    for t in TIPOS:
        s = show[show.tipo == t]
        r = resto[resto.tipo == t]
        ds, ns = drb(s)
        dr, nr = drb(r)
        pesos[t] = len(s) / total_show if total_show else 0
        filas.append(dict(tipo=t, DRB_show=ds, n_show=ns, DRB_resto=dr, n_resto=nr,
                          aviso='' if (ns >= MIN_TIROS and nr >= MIN_TIROS) else f'menos de {MIN_TIROS} tiros en un grupo'))
    valido = [f for f in filas if f['aviso'] == '']
    ps = {f['tipo']: pesos[f['tipo']] for f in valido}
    z = sum(ps.values())
    ds_tot, _ = drb(show[show.tipo.isin([f['tipo'] for f in valido])])
    dr_std = sum(ps[f['tipo']] / z * f['DRB_resto'] for f in valido if not np.isnan(f['DRB_resto'])) if z else np.nan
    return ds_tot, dr_std, pd.DataFrame(filas)


def main(ev_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    filas = []
    for g in GAMES:
        filas += filas_partido(g, ev_dir)
    df = pd.DataFrame(filas)
    base = df[df.estado.isin(['rebote defensivo', 'rebote ofensivo'])].copy()
    base['tipo'] = base['locationType']
    show = base[base.cobertura == 'show']
    resto = base[base.cobertura == 'resto']

    ds_tot, dr_std, tabla = estandarizado(show, resto)
    dif_std = ds_tot - dr_std
    tabla.to_csv(os.path.join(out_dir, 'rebote_tipo_por_tipo.csv'), index=False)

    # Interval by resampling games, with the same standardisation in each repetition
    rng = np.random.default_rng(2026)
    partidos = sorted(set(show.game) | set(resto.game))
    difs = []
    for _ in range(REPS):
        m = rng.choice(partidos, size=len(partidos), replace=True)
        s = pd.concat([show[show.game == g] for g in m])
        r = pd.concat([resto[resto.game == g] for g in m])
        a, dr_s, _ = estandarizado(s, r)
        if not np.isnan(a) and not np.isnan(dr_s):
            difs.append(a - dr_s)
    lo, hi = np.nanpercentile(difs, [2.5, 97.5]) if difs else (np.nan, np.nan)

    resumen = pd.DataFrame([
        dict(medida='DRB% show', valor=round(ds_tot * 100, 1)),
        dict(medida='DRB% resto, estandarizado al tipo de bloqueo del show', valor=round(dr_std * 100, 1)),
        dict(medida='Diferencia (pp) [IC 95 %]', valor=f'{dif_std * 100:+.1f} [{lo * 100:+.1f}; {hi * 100:+.1f}]'),
    ])
    resumen.to_csv(os.path.join(out_dir, 'rebote_tipo_resumen.csv'), index=False)

    # Not standardised, to compare with Annex A
    print(resumen.to_string(index=False))
    print()
    print(tabla.to_string(index=False))
    print()
    print('Type mix — show:', show.tipo.value_counts().to_dict())
    print('Type mix — rest:', resto.tipo.value_counts().to_dict())


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
