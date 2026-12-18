"""Example plays: one real action per failure reason of the framework, drawn on the court at three moments.

Moments:
  1. The screen (frame of the pick).
  2. The failure (primer_frame: the first role that fails in the action).
  3. The consequence (end of Phase 2, or +2 s if no end is recorded).

Labels (no player names):
  Attackers: H = ball handler, S = screener, and N'/GK'/L' = the attacker marked by each defensive role.
  Defenders: BD = ball handler's defender, SD = screener's defender, N = Next, GK = Goalkeeper, L = Last, – = no role.
  The role responsible for the first failure is highlighted with a ring.

Usage:
    python jugadas_ejemplo.py <events_folder> <tracking_folder> <shows_roles_fases.csv> <output_folder>
"""
import glob
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marco_pipeline import HOOP_X, buscar, leer_tracking  # noqa: E402

NARANJA = '#fd6a0f'
FONDO = '#0F0F0F'
LINEA = '#8a8a8a'
EN = {
    'F1: el manejador gana la línea y ataca': 'Phase 1: ball handler turns the corner and attacks',
    'F1: pase a la espalda': 'Phase 1: pass behind the defence',
    'F1: pase directo a la esquina': 'Phase 1: direct pass to the corner',
    'F1: pase limpio al bloqueador': 'Phase 1: clean pass to the screener',
    'F1: su atacante recibe y tira o le rebasa': 'Phase 1: his man catches and shoots or gets past him',
    'F2: caída antes de que recupere el defensor del bloqueador': "Phase 2: screener rolls before his defender recovers",
    'F2: caída tras recuperar': 'Phase 2: screener rolls after his defender recovers',
    'F2: el bloqueador recibe solo': 'Phase 2: screener receives alone',
    'F2: el manejador asiste desde la pintura': 'Phase 2: ball handler assists from the paint',
    'F2: no recupera a tiempo': "Phase 2: screener's defender does not recover in time",
    'F2: pierde el 1c1 (su atacante toca la pintura)': 'Phase 2: loses the 1-on-1, his man touches the paint',
    'F2: pierde el 1c1 en la esquina': 'Phase 2: loses the 1-on-1 in the corner',
    'F2: tiro liberado de su atacante': 'Phase 2: open shot for his man',
    'cierre F1: pase a la esquina sin Next': 'Closing Phase 1: pass to the corner with no Next',
    'cierre F1: rompen el bloqueo y tira el manejador': 'Closing Phase 1: screen broken, ball handler shoots',
    'cierre F1: tira el receptor del pase a la espalda': 'Closing Phase 1: pass-behind receiver shoots',
    'cierre F1: tira el receptor del pase hacia el lado de la jugada': 'Closing Phase 1: pass-out receiver shoots on the play side',
    'cierre F1: tiro en la continuación del bloqueador': "Closing Phase 1: shot after the screener's roll",
    'cierre F1: triangulan con el bloqueador': 'Closing Phase 1: triangle with the screener',
}
ROL_DEF = {'next': 'N', 'goalkeeper': 'GK', 'last': 'L', 'bal': 'BD', 'bloq': 'SD', 'sin_rol': '–'}
ROL_RESP = {'next': 'next', 'gk': 'goalkeeper', 'last': 'last', 'bal': 'bal', 'bloq': 'bloq', 'sin_rol': 'sin_rol'}
RESP_NOMBRE = {'bal': 'Ball defender', 'bloq': 'Screener defender', 'next': 'Next', 'gk': 'Goalkeeper',
               'last': 'Last', 'sin_rol': 'Unassigned'}


def dibujar_pista(ax):
    ax.set_facecolor(FONDO)
    ax.add_patch(plt.Rectangle((-47, -25), 94, 50, fill=False, ec=LINEA, lw=1.2))
    ax.plot([0, 0], [-25, 25], color=LINEA, lw=0.8)
    ax.add_patch(plt.Circle((0, 0), 6, fill=False, ec=LINEA, lw=0.8))
    ax.add_patch(plt.Rectangle((28, -8), 19, 16, fill=False, ec=LINEA, lw=0.8))
    ax.add_patch(plt.Rectangle((-47, -8), 19, 16, fill=False, ec=LINEA, lw=0.8))
    for s in (-1, 1):
        ax.add_patch(plt.Circle((s * HOOP_X, 0), 0.75, fill=False, ec=NARANJA, lw=1.2))
    ax.set_xlim(-48, 48)
    ax.set_ylim(-26, 26)
    ax.set_aspect('equal')
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)


def pintar(ax, pos, marcas, resp_id, titulo):
    dibujar_pista(ax)
    if 'ball' in pos:
        bx, by = pos['ball']
        ax.scatter(bx, by, s=60, c='#ffffff', edgecolors='#000000', zorder=5)
    for pid, (x, y) in pos.items():
        if pid == 'ball' or pid not in marcas:
            continue
        rol, tipo = marcas[pid]
        if tipo == 'ataque':
            ax.scatter(x, y, s=260, c=NARANJA, edgecolors='#ffffff', lw=0.8, zorder=4)
            ax.text(x, y, rol, ha='center', va='center', fontsize=7, color='#000000', fontweight='bold', zorder=6)
        else:
            ax.scatter(x, y, s=260, c='#2b2b2b', edgecolors='#ffffff', lw=0.8, zorder=4)
            ax.text(x, y, rol, ha='center', va='center', fontsize=7, color='#ffffff', fontweight='bold', zorder=6)
            if pid == resp_id:
                ax.scatter(x, y, s=520, facecolors='none', edgecolors=NARANJA, lw=2, zorder=3)
    ax.set_title(titulo, fontsize=9, color='#ffffff')


def marcas_de(p, fila):
    """Dictionary id → (label, 'ataque'|'defensa' = offence|defence) with the two sides of the screen and the roles of the action."""
    m = {}
    m[int(p['ballhandlerId'])] = ('H', 'ataque')
    m[int(p['screenerId'])] = ('S', 'ataque')
    m[int(p['ballhandlerDefId'])] = ('BD', 'defensa')
    m[int(p['screenerDefId'])] = ('SD', 'defensa')
    for col, etiqueta in [('next', 'N'), ('goalkeeper', 'GK'), ('last', 'L'), ('sin_rol', '–')]:
        v = fila.get(col)
        if pd.notna(v):
            m[int(v)] = (etiqueta, 'defensa')
    for col, etiqueta in [('next_atac', "N'"), ('gk_atac', "GK'"), ('last_atac', "L'"), ('sin_rol_atac', "–'")]:
        v = fila.get(col)
        if pd.notna(v):
            m[int(v)] = (etiqueta, 'ataque')
    return m


def jugadas(ev_dir, tr_dir, csv_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    d = pd.read_csv(csv_path)
    f = d[d.primer_motivo.notna()].copy()
    elegidas = []
    for motivo, sub in f.groupby('primer_motivo'):
        con_final = sub[sub.f3_motivo.notna()]
        elegidas.append((motivo, (con_final if len(con_final) else sub).iloc[0]))

    resumen = []
    for motivo, fila in elegidas:
        game = int(fila['game'])
        ev = json.load(open(buscar(ev_dir, f'{game}_dynamic_events*.json')))
        p = next(x for x in ev['picks'] if x['id'] == fila['pick'])
        f0 = int(fila['frame'])
        f1 = int(fila['primer_frame']) if pd.notna(fila['primer_frame']) else f0 + 25
        f2 = int(fila['f2_fin_frame']) if pd.notna(fila['f2_fin_frame']) else f1 + 50
        tr = leer_tracking(buscar(tr_dir, f'{game}_tracking_data*.jsonl.gz'), [f0, f1, f2])
        marcas = marcas_de(p, fila)
        resp = fila['primer_responsable']
        resp_id = None
        if resp in ('bal', 'bloq', 'next', 'gk', 'last', 'sin_rol'):
            clave = {'bal': 'ballhandlerDefId', 'bloq': 'screenerDefId', 'next': 'next', 'gk': 'goalkeeper',
                     'last': 'last', 'sin_rol': 'sin_rol'}[resp]
            resp_id = int(p[clave]) if clave in p else (int(fila[clave]) if pd.notna(fila.get(clave)) else None)

        fig, axes = plt.subplots(1, 3, figsize=(12, 4.6), facecolor=FONDO)
        pintar(axes[0], tr[f0], marcas, None, '1. The screen')
        pintar(axes[1], tr[f1], marcas, resp_id, '2. The failure')
        pintar(axes[2], tr[f2], marcas, None, '3. The consequence')
        fig.suptitle(EN.get(motivo, motivo), color='#ffffff', fontsize=12, fontweight='bold')
        pie = (f"Responsible: {RESP_NOMBRE.get(resp, resp)} · Outcome: {fila.get('f3_motivo', '—')} · "
               f"Attack advantage: {int(fila['n_ventajas']) if pd.notna(fila['n_ventajas']) else 0}")
        fig.text(0.5, 0.02, pie, ha='center', color='#B3B3B3', fontsize=9)
        plt.tight_layout(rect=[0, 0.05, 1, 0.93])
        nombre = motivo.replace(':', '').replace(' ', '_').replace('(', '').replace(')', '').replace('/', '-')
        ruta = os.path.join(out_dir, f'{nombre}.png')
        fig.savefig(ruta, dpi=160, facecolor=FONDO)
        plt.close(fig)
        resumen.append(dict(motivo=motivo, motivo_en=EN.get(motivo, motivo), partido=game, pick=fila['pick'], responsable=resp,
                            resultado=fila.get('f3_motivo'), archivo=ruta))
    pd.DataFrame(resumen).to_csv(os.path.join(out_dir, 'jugadas_ejemplo.csv'), index=False)
    print(pd.DataFrame(resumen)[['motivo', 'partido', 'responsable', 'resultado']].to_string(index=False))


if __name__ == '__main__':
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    jugadas(*sys.argv[1:5])
