"""Well-defended example plays: real actions in which the defence wins the phase.

Cases:
  A. Well-executed show in Phase 1: the screen gives no advantage (the 2-on-2 dies or the pass out is neutralised).
  B. Complete defence: wins Phase 1, Phase 2 and Phase 3, with no advantages for the offence.

Uses the same drawing as jugadas_ejemplo.py (three moments on the court, no names).

Usage:
    python3 -I jugadas_bien.py <events_folder> <tracking_folder> <shows_roles_fases.csv> <output_folder>
"""
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marco_pipeline import buscar, leer_tracking  # noqa: E402
from jugadas_ejemplo import FONDO, NARANJA, marcas_de, pintar  # noqa: E402

CASOS = {
    'A_show_bien_hecho_fase1': dict(
        titulo='Show well defended: the 2-on-2 dies in Phase 1',
        filtro=lambda d: (d.f1_exito == 1) & (d.hay_pase_fuera == 0) & d.f2_exito.isna(),
    ),
    'B_defensa_completa': dict(
        titulo='Full defence: wins Phases 1, 2 and 3 with no attack advantage',
        filtro=lambda d: (d.f1_exito == 1) & (d.f2_exito == 1) & (d.f3_exito == 1) & (d.n_ventajas == 0),
    ),
}


def jugadas_bien(ev_dir, tr_dir, csv_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    d = pd.read_csv(csv_path)
    resumen = []
    for clave, caso in CASOS.items():
        sub = d[caso['filtro'](d)]
        if sub.empty:
            print(f'{clave}: sin casos')
            continue
        fila = sub.iloc[0]
        game = int(fila['game'])
        ev = json.load(open(buscar(ev_dir, f'{game}_dynamic_events*.json')))
        p = next(x for x in ev['picks'] if x['id'] == fila['pick'])
        f0 = int(fila['frame'])
        f1 = f0 + 25                      # one second after the screen: the defence can be seen acting
        f2 = int(fila['f2_fin_frame']) if pd.notna(fila.get('f2_fin_frame')) else f0 + 75
        tr = leer_tracking(buscar(tr_dir, f'{game}_tracking_data*.jsonl.gz'), [f0, f1, f2])
        marcas = marcas_de(p, fila)

        fig, axes = plt.subplots(1, 3, figsize=(12, 4.6), facecolor=FONDO)
        pintar(axes[0], tr[f0], marcas, None, '1. The screen')
        pintar(axes[1], tr[f1], marcas, None, '2. The defence reacts')
        pintar(axes[2], tr[f2], marcas, None, '3. The outcome')
        fig.suptitle(caso['titulo'], color='#ffffff', fontsize=12, fontweight='bold')
        pie = (f"Defence wins Phase 1: {'yes' if fila.f1_exito == 1 else 'no'} · "
               f"Phase 2: {'yes' if pd.notna(fila.f2_exito) and fila.f2_exito == 1 else 'not reached / n.a.'} · "
               f"Attack advantages: {int(fila['n_ventajas']) if pd.notna(fila['n_ventajas']) else 0}")
        fig.text(0.5, 0.02, pie, ha='center', color='#B3B3B3', fontsize=9)
        plt.tight_layout(rect=[0, 0.05, 1, 0.93])
        ruta = os.path.join(out_dir, f'{clave}.png')
        fig.savefig(ruta, dpi=160, facecolor=FONDO)
        plt.close(fig)
        resumen.append(dict(caso=clave, partido=game, pick=fila['pick'], f1_exito=fila.f1_exito,
                            f2_exito=fila.f2_exito, f3_exito=fila.f3_exito, archivo=ruta))
    pd.DataFrame(resumen).to_csv(os.path.join(out_dir, 'jugadas_bien.csv'), index=False)
    print(pd.DataFrame(resumen).to_string(index=False))


if __name__ == '__main__':
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    jugadas_bien(*sys.argv[1:5])
