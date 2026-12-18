"""'Whiteboard' format test v3 (LN Data reference).

- Half court with visible lines, including the half-court line.
- Screen bar between the screener and his defender (fixed from the pick).
- Ball trajectory with an arrow.
- Orange box on the right with the error and the role pointed out.
- Data panel below (only figures from the rule and the tracking).
- Slow motion (12 fps) and the last frame is held for 3 s.
"""
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.animation as animation  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Circle  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, '/home/claude/repo_ac2/framework_analysis')
from marco_pipeline import HOOP_X, buscar, leer_tracking  # noqa: E402
from jugadas_ejemplo import EN, RESP_NOMBRE, marcas_de  # noqa: E402
from jugadas_video import elegir_casos, resolver_resp_id  # noqa: E402
from jugadas_media import RAZON, DEFAULT_RAZON  # noqa: E402

AZUL = '#0b1424'
LINEA = '#8ea2c4'
PANEL = '#0F1B2E'
NARANJA = '#fd6a0f'
BLANCO = '#f2f5fa'
GRIS = '#9aa3b2'
FPS_ORIG = 25
FPS_OUT = 12          # slow motion: the same action takes twice as long
HOLD_S = 3            # seconds the last frame is held
HALF = 47.0


def cancha(ax):
    """Half court with regulation measures (feet). Baseline at x = 47, half court at x = 0."""
    ax.set_facecolor(AZUL)
    kw = dict(color=LINEA, lw=2.4)
    B = 47.0          # baseline
    AROS = 41.75      # centro del aro: 5,25 pies desde el fondo
    TL = 28.0         # free-throw line: 19 feet from the baseline
    # 1. Perimeter of the half court and half-court line
    ax.plot([0, B, B, 0, 0], [-25, -25, 25, 25, -25], **kw)
    ax.plot([0, 0], [-25, 25], **kw)
    # 2. Paint: 16 feet wide (y = ±8), from the baseline to the free-throw line
    ax.plot([TL, TL, B, B, TL], [-8, 8, 8, -8, -8], **kw)
    # 3. Free throw: 6-foot circle. The part outside the paint is solid; inside, dotted
    a_fuera = np.linspace(np.pi / 2, 3 * np.pi / 2, 90)
    a_dentro = np.linspace(-np.pi / 2, np.pi / 2, 90)
    ax.plot(TL + 6 * np.cos(a_fuera), 6 * np.sin(a_fuera), **kw)
    ax.plot(TL + 6 * np.cos(a_dentro), 6 * np.sin(a_dentro), color=LINEA, lw=2.4, ls='--')
    # 4. Hoop (18 inches in diameter) and backboard 4 feet from the baseline
    ax.add_patch(Circle((AROS, 0), 0.75, fill=False, ec=NARANJA, lw=2.4))
    ax.plot([43, 43], [-3, 3], color=LINEA, lw=3.5)
    # 5. Restricted area: 4-foot radius around the hoop
    a_rest = np.linspace(np.pi / 2, 3 * np.pi / 2, 60)
    ax.plot(AROS + 4 * np.cos(a_rest), 4 * np.sin(a_rest), **kw)
    # 6. Three-point line: radius 23.75 feet; corners at 22 feet from the centre line (3 feet from the sideline)
    R = 23.75
    th = np.arcsin(22.0 / R)
    ang = np.linspace(np.pi - th, np.pi + th, 120)
    ax.plot(AROS + R * np.cos(ang), R * np.sin(ang), **kw)
    x_esq = AROS - np.sqrt(R ** 2 - 22.0 ** 2)
    ax.plot([x_esq, B], [22, 22], **kw)
    ax.plot([x_esq, B], [-22, -22], **kw)
    ax.set_xlim(-1, B + 1)
    ax.set_ylim(-26, 26)
    ax.set_aspect('equal')
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)


def clip(tr, frames, marcas, side, p, resp_id, f1, titulo, rol, razon, veredicto, ruta):
    f0 = frames[0]
    fin = frames[-1]
    t_fallo = (f1 - f0) / FPS_ORIG
    t_fin = (fin - f0) / FPS_ORIG

    fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=AZUL)
    ax = fig.add_axes([0.02, 0.08, 0.60, 0.84])
    fig.text(0.03, 0.955, titulo, color=BLANCO, fontsize=26, fontweight='bold', va='center')
    fig.text(0.97, 0.955, 'LN Data', color=NARANJA, fontsize=22, fontweight='bold', va='center', ha='right')

    pos0 = tr[f0]
    scr = pos0.get(int(p['screenerId']))
    scr_def = pos0.get(int(p['screenerDefId']))

    writer = animation.FFMpegWriter(fps=FPS_OUT, bitrate=6000, codec='libx264',
                                    extra_args=['-pix_fmt', 'yuv420p', '-movflags', '+faststart'])
    temp = []
    secuencia = list(frames) + [fin] * (HOLD_S * FPS_OUT)
    with writer.saving(fig, ruta, dpi=100):
        for f in secuencia:
            for a in temp:
                a.remove()
            temp.clear()
            ax.clear()
            cancha(ax)
            pos = tr[f]
            s_now, sd_now = pos.get(int(p['screenerId'])), pos.get(int(p['screenerDefId']))
            if s_now and sd_now:
                ax.plot([side * s_now[0], side * sd_now[0]], [s_now[1], sd_now[1]],
                        color=GRIS, lw=9, alpha=0.85, solid_capstyle='round', zorder=2)
            ball_path = [tr[k]['ball'] for k in frames if k <= f and 'ball' in tr[k]]
            if len(ball_path) > 1:
                xs = [side * q[0] for q in ball_path]
                ys = [q[1] for q in ball_path]
                ax.plot(xs, ys, color=BLANCO, lw=3.0, alpha=0.9, zorder=3)
                ax.annotate('', xy=(xs[-1], ys[-1]), xytext=(xs[-2], ys[-2]),
                            arrowprops=dict(arrowstyle='-|>', color=BLANCO, lw=3.0, mutation_scale=28), zorder=4)
            for pid, (x, y) in pos.items():
                if pid == 'ball' or pid not in marcas:
                    continue
                xx = side * x
                rol_m, tipo = marcas[pid]
                if tipo == 'ataque':
                    ax.scatter(xx, y, s=900, c=NARANJA, edgecolors=BLANCO, lw=1.2, zorder=6)
                    ax.text(xx, y, rol_m, ha='center', va='center', fontsize=12, color='#000000',
                            fontweight='bold', zorder=7)
                else:
                    ax.scatter(xx, y, s=900, c=BLANCO, edgecolors=AZUL, lw=1.2, zorder=6)
                    ax.text(xx, y, rol_m, ha='center', va='center', fontsize=12, color=AZUL,
                            fontweight='bold', zorder=7)
                if f >= f1 and pid == resp_id:
                    ax.scatter(xx, y, s=2200, facecolors='none', edgecolors=NARANJA, lw=4, zorder=5)

            if f < f1:
                cab, txt = '1 · Screen', 'The screen is set. Watch the defenders.'
            elif f < fin:
                cab, txt = f'2 · ERROR · {rol}', razon
            else:
                cab, txt = f'3 · Outcome: {veredicto}', titulo
            temp.append(fig.add_artist(FancyBboxPatch((0.66, 0.64), 0.31, 0.24,
                        boxstyle='round,pad=0.005,rounding_size=0.01', fc=AZUL, ec=NARANJA, lw=3,
                        transform=fig.transFigure, zorder=10)))
            temp.append(fig.text(0.685, 0.84, cab, color=NARANJA, fontsize=20, fontweight='bold', va='center', zorder=11))
            temp.append(fig.text(0.685, 0.76, txt, color=BLANCO, fontsize=16, va='center', zorder=11, wrap=True))

            temp.append(fig.add_artist(FancyBboxPatch((0.66, 0.08), 0.31, 0.50,
                        boxstyle='round,pad=0.005,rounding_size=0.01', fc=PANEL, ec=LINEA, lw=2,
                        transform=fig.transFigure, zorder=9)))
            temp.append(fig.text(0.685, 0.53, 'PLAY FACTS', color=GRIS, fontsize=16, fontweight='bold', va='center', zorder=11))
            temp.append(fig.text(0.685, 0.47, f'Responsible: {rol}', color=BLANCO, fontsize=18, fontweight='bold', va='center', zorder=11))
            t_now = (f - f0) / FPS_ORIG
            filas = [(0.0, 'Screen set', 'pick'), (t_fallo, 'Failure', rol), (t_fin, 'Result', veredicto)]
            y = 0.40
            for t, etiqueta, detalle in filas:
                if t_now + 1e-9 < t:
                    break
                temp.append(fig.text(0.685, y, f'{t:4.1f} s', color=NARANJA, fontsize=17, fontweight='bold', va='center', zorder=11))
                temp.append(fig.text(0.775, y, f'{etiqueta}: {detalle}', color=BLANCO, fontsize=17, va='center', zorder=11))
                y -= 0.07
            temp.append(fig.text(0.685, 0.13, 'Times are counted from the screen.\nSource: SkillCorner tracking, 25 fps.',
                                 color=GRIS, fontsize=13, va='center', zorder=11, linespacing=1.6))
            writer.grab_frame()
    plt.close(fig)


def main(ev_dir, tr_dir, csv_path, ruta):
    d = pd.read_csv(csv_path)
    casos = [c for c in elegir_casos(d) if c[0] == 'bal' and c[1] == 'F1: pase limpio al bloqueador']
    resp, motivo, fila = casos[0]
    game = int(fila['game'])
    ev = json.load(open(buscar(ev_dir, f'{game}_dynamic_events*.json')))
    p = next(x for x in ev['picks'] if x['id'] == fila['pick'])
    f0 = int(fila['frame'])
    f1 = int(fila['primer_frame'])
    f2 = int(fila['f2_fin_frame']) if pd.notna(fila['f2_fin_frame']) else f1 + 50
    f2 = min(max(f2, f1 + FPS_ORIG), f1 + 6 * FPS_ORIG)
    frames = list(range(f0, f2 + 1))
    tr = leer_tracking(buscar(tr_dir, f'{game}_tracking_data*.jsonl.gz'), frames)
    marcas = marcas_de(p, fila)
    side = 1 if tr[f0].get(int(p['ballhandlerId']), (0, 0))[0] >= 0 else -1
    resp_id = resolver_resp_id(p, fila, resp)
    titulo = EN.get(motivo, motivo)
    veredicto = 'basket' if fila.get('f3_motivo') == 'canasta' else str(fila.get('f3_motivo'))
    clip(tr, frames, marcas, side, p, resp_id, f1, titulo, RESP_NOMBRE.get(resp, resp),
         RAZON.get(titulo, DEFAULT_RAZON), veredicto, ruta)
    print('ok', ruta, 'game', game, 'pick', fila['pick'])


if __name__ == '__main__':
    os.makedirs('/home/claude/resultados_marco/pizarra', exist_ok=True)
    main('/mnt/user-data/uploads', '/home/claude/tr_scratch', '/home/claude/resultados_marco/shows_roles_fases.csv',
         '/home/claude/resultados_marco/pizarra/test_bal_F1_pase_limpio_v4.mp4')
