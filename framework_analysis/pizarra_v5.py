"""Prueba de formato 'pizarra' v5 (LN Data).

Notación táctica:
  - Movimiento sin balón: línea continua con punta de flecha (trayectoria del bloqueador tras el bloqueo).
  - Pase: línea discontinua con punta de flecha, del pasador al receptor (calculado del tracking: cambio de quien lleva el balón).
  - Bote: línea ondulada con punta de flecha (trayectoria de quien lleva el balón antes del primer pase).
  - Bloqueo: línea continua terminada en barra perpendicular (T) en el punto del bloqueo.
Marcas:
  - Círculo naranja alrededor de quien lleva el balón (calculado: jugador más cercano al balón).
  - Aspa roja en el defensor responsable del primer fallo, desde ese momento.
Ritmo: cámara lenta (12 fps); se detiene 2 s en el fallo y el último fotograma se mantiene 3 s.
"""
import textwrap
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.animation as animation  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, '/home/claude/repo_ac2/analisis_marco')
sys.path.insert(0, '/home/claude/resultados_marco')
from marco_pipeline import buscar, leer_tracking  # noqa: E402
from jugadas_ejemplo import EN, RESP_NOMBRE, marcas_de  # noqa: E402
from jugadas_video import elegir_casos, resolver_resp_id  # noqa: E402
from jugadas_media import RAZON, DEFAULT_RAZON  # noqa: E402
from pizarra_v4 import cancha, AZUL, LINEA, PANEL, NARANJA, BLANCO, GRIS  # noqa: E402

ROJO = '#ff3b3b'
FPS_ORIG = 25
FPS_OUT = 12
HOLD_ERROR_S = 2
HOLD_END_S = 3


def holder_at(pos, umbral=3.5, permitidos=None):
    """Jugador más cercano al balón (dentro de umbral). Si se pasa 'permitidos', solo cuenta esos ids (p. ej. ataque)."""
    if 'ball' not in pos:
        return None
    bx, by = pos['ball']
    mejor, dmin = None, umbral
    for pid, (x, y) in pos.items():
        if pid == 'ball':
            continue
        if permitidos is not None and pid not in permitidos:
            continue
        d = np.hypot(x - bx, y - by)
        if d < dmin:
            mejor, dmin = pid, d
    return mejor


def eventos_pase(tr, frames, atacantes):
    """Pases = cambio de poseedor entre dos jugadores de ataque."""
    pases, last = [], None
    for k in frames:
        h = holder_at(tr[k], permitidos=atacantes)
        if h in atacantes:
            if last is not None and h != last:
                pases.append((k, last, h))
            last = h
    return pases


def flecha(ax, a, b, estilo='-', color=BLANCO, lw=2.6, zorder=4):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle='-|>', mutation_scale=22, color=color, lw=lw,
                                 linestyle=estilo, zorder=zorder, shrinkA=0, shrinkB=0))


def ondulada(ax, pts, color=BLANCO):
    pts = np.array(pts)
    if len(pts) < 2:
        return
    d = np.diff(pts, axis=0)
    seg = np.hypot(d[:, 0], d[:, 1])
    s = np.concatenate([[0], np.cumsum(seg)])
    n = np.hypot(-d[:, 1], d[:, 0]) / np.maximum(seg, 1e-9)
    off = 0.7 * np.sin(s * 2.2)
    xs = pts[:, 0] + off * np.r_[(-d[:, 1] / np.maximum(seg, 1e-9)), (-d[-1, 1] / max(seg[-1], 1e-9))]
    ys = pts[:, 1] + off * np.r_[(d[:, 0] / np.maximum(seg, 1e-9)), (d[-1, 0] / max(seg[-1], 1e-9))]
    ax.plot(xs, ys, color=color, lw=2.2, zorder=4)
    flecha(ax, (xs[-2], ys[-2]), (xs[-1], ys[-1]), color=color, lw=2.2)


def leyenda(fig):
    lg = fig.add_axes([0.66, 0.03, 0.31, 0.44])
    lg.set_facecolor(PANEL)
    lg.set_xlim(0, 1)
    lg.set_ylim(0, 1)
    lg.set_xticks([])
    lg.set_yticks([])
    for sp in lg.spines.values():
        sp.set_color(LINEA)
    lg.text(0.04, 0.95, 'LEGEND', color=GRIS, fontsize=14, fontweight='bold', va='center')
    lg.scatter([0.06], [0.87], s=380, c=NARANJA, edgecolors=BLANCO, zorder=5)
    lg.text(0.12, 0.87, 'Attack (orange)', color=BLANCO, fontsize=13, va='center')
    lg.scatter([0.56], [0.87], s=380, c=BLANCO, edgecolors=AZUL, zorder=5)
    lg.text(0.62, 0.87, 'Defence (white)', color=BLANCO, fontsize=13, va='center')
    lg.text(0.04, 0.78, 'H ball handler · S screener · N′ GK′ L′ attacker of Next / GK / Last',
            color=GRIS, fontsize=10, va='center')
    lg.text(0.04, 0.72, 'BD ball defender · SD screener defender · N Next',
            color=GRIS, fontsize=11, va='center')
    lg.text(0.04, 0.67, 'GK Goalkeeper · L Last · – no role', color=GRIS, fontsize=11, va='center')
    filas = [
        (0.62, 'Off-ball movement', '-', None),
        (0.53, 'Pass', '--', None),
        (0.44, 'Dribble', 'ondulada', None),
        (0.35, 'Screen (bar = screen point)', 'T', None),
    ]
    for y, txt, tipo, _ in filas:
        if tipo == 'ondulada':
            xs = np.linspace(0.04, 0.16, 40)
            lg.plot(xs, y + 0.015 * np.sin(np.linspace(0, 10, 40)), color=BLANCO, lw=2.2)
            flecha(lg, (0.15, y), (0.17, y), color=BLANCO, lw=2.2)
        elif tipo == 'T':
            lg.plot([0.04, 0.14], [y, y], color=BLANCO, lw=2.6)
            lg.plot([0.14, 0.14], [y - 0.03, y + 0.03], color=BLANCO, lw=3)
        else:
            flecha(lg, (0.04, y), (0.17, y), estilo=tipo, color=BLANCO, lw=2.2)
        lg.text(0.22, y, txt, color=BLANCO, fontsize=12, va='center')
    lg.scatter([0.06], [0.23], s=600, facecolors='none', edgecolors=NARANJA, lw=3, zorder=5)
    lg.text(0.12, 0.23, 'Orange ring = ball holder', color=BLANCO, fontsize=12, va='center')
    lg.scatter([0.06], [0.12], marker='X', s=380, c=ROJO, edgecolors=BLANCO, zorder=5)
    lg.text(0.12, 0.12, 'Red X = first failure (responsible)', color=BLANCO, fontsize=12, va='center')
    return lg


def clip(tr, frames, marcas, side, p, resp_id, f1, titulo, rol, razon, veredicto, ruta,
         outcome_txt='', tiro_ini=None):
    f0, fin = frames[0], frames[-1]
    t_fallo = (f1 - f0) / FPS_ORIG
    t_fin = (fin - f0) / FPS_ORIG
    bh_id = int(p['ballhandlerId'])
    scr_id = int(p['screenerId'])
    atacantes = {pid for pid, (_, t) in marcas.items() if t == 'ataque'}
    pases = eventos_pase(tr, frames, atacantes)
    primer_pase = pases[0][0] if pases else fin
    # Inicio de la circulación con ventaja: primer pase después del fallo
    circ_ini = next((k for k, _, _ in pases if k > f1), None)

    fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=AZUL)
    ax = fig.add_axes([0.02, 0.08, 0.60, 0.84])
    fig.text(0.03, 0.955, titulo, color=BLANCO, fontsize=26, fontweight='bold', va='center')
    leyenda(fig)

    writer = animation.FFMpegWriter(fps=FPS_OUT, bitrate=6000, codec='libx264',
                                    extra_args=['-pix_fmt', 'yuv420p', '-movflags', '+faststart'])
    secuencia = [k for k in frames if k <= f1] + [f1] * (HOLD_ERROR_S * FPS_OUT) \
        + [k for k in frames if k > f1] + [fin] * (HOLD_END_S * FPS_OUT)
    temp = []
    bloque_pos0 = tr[f0]
    bh0 = bloque_pos0.get(bh_id)
    scr0 = bloque_pos0.get(scr_id)
    # Punto fijo del fallo: dónde estaba el defensor responsable en el momento del error (no se mueve con él)
    xf = tr[f1].get(resp_id) if resp_id is not None else None
    with writer.saving(fig, ruta, dpi=100):
        for f in secuencia:
            for a in temp:
                a.remove()
            temp.clear()
            ax.clear()
            cancha(ax)
            pos = tr[f]

            # Bote: trayectoria de quien lleva el balón hasta su primer pase (o hasta ahora)
            fin_bote = min(f, primer_pase)
            pts_bh = [(side * tr[k][bh_id][0], tr[k][bh_id][1]) for k in frames
                      if f0 <= k <= fin_bote and bh_id in tr[k]]
            if len(pts_bh) > 1 and fin_bote >= f0:
                ondulada(ax, pts_bh)

            # Movimiento sin balón: trayectoria del bloqueador desde el bloqueo
            pts_scr = [(side * tr[k][scr_id][0], tr[k][scr_id][1]) for k in frames
                       if f0 <= k <= f and scr_id in tr[k]]
            if len(pts_scr) > 1:
                ax.plot([q[0] for q in pts_scr], [q[1] for q in pts_scr], color=BLANCO, lw=2.6, zorder=4)
                flecha(ax, pts_scr[-2], pts_scr[-1], color=BLANCO, lw=2.6)

            # Bloqueo: barra perpendicular (T) en el punto del bloqueo, orientada hacia el manejador
            if scr0 and bh0:
                sx, sy = side * scr0[0], scr0[1]
                hx, hy = side * bh0[0], bh0[1]
                u = np.array([hx - sx, hy - sy])
                u = u / max(np.hypot(*u), 1e-9)
                perp = np.array([-u[1], u[0]])
                ax.plot([sx - 1.8 * perp[0], sx + 1.8 * perp[0]], [sy - 1.8 * perp[1], sy + 1.8 * perp[1]],
                        color=BLANCO, lw=4, zorder=4)

            # Tiro: trayectoria del balón desde el lanzamiento (línea naranja punteada)
            if tiro_ini is not None and f >= tiro_ini:
                pts_t = [(side * tr[k]['ball'][0], tr[k]['ball'][1]) for k in frames
                         if tiro_ini <= k <= f and 'ball' in tr[k]]
                if len(pts_t) > 1:
                    ax.plot([q[0] for q in pts_t], [q[1] for q in pts_t], color=NARANJA, lw=2.4,
                            ls=':', zorder=5)

            # Pases: flecha discontinua del pasador al receptor, desde el momento del pase
            for k, de, a in pases:
                if k <= f and de in pos and a in pos:
                    xa, ya = pos[de] if k == f else tr[k][de]
                    xb, yb = pos[a]
                    flecha(ax, (side * xa, ya), (side * xb, yb), estilo='--', color=BLANCO, lw=2.4)

            # Jugadores
            for pid, (x, y) in pos.items():
                if pid == 'ball' or pid not in marcas:
                    continue
                xx = side * x
                rol_m, tipo = marcas[pid]
                if tipo == 'ataque':
                    ax.scatter(xx, y, s=560, c=NARANJA, edgecolors=BLANCO, lw=1.2, zorder=7)
                    ax.text(xx, y, rol_m, ha='center', va='center', fontsize=10, color='#000000',
                            fontweight='bold', zorder=8)
                else:
                    ax.scatter(xx, y, s=560, c=BLANCO, edgecolors=AZUL, lw=1.2, zorder=6)
                    ax.text(xx, y, rol_m, ha='center', va='center', fontsize=10, color=AZUL,
                            fontweight='bold', zorder=6)

            # Círculo naranja sobre quien lleva el balón
            h = holder_at(pos, permitidos=atacantes)
            tiro_hecho = tiro_ini is not None and f >= tiro_ini  # desde el lanzamiento no hay anillo de portador
            if h is not None and h in pos and not tiro_hecho:
                hx, hy = pos[h]
                ax.scatter(side * hx, hy, s=2600, facecolors='none', edgecolors=NARANJA, lw=3.5, zorder=8)

            # Balón: punto naranja en la posición real del balón en cada frame
            if 'ball' in pos:
                bx, by = pos['ball']
                ax.scatter(side * bx, by, s=150, c=NARANJA, edgecolors=BLANCO, lw=1.0, zorder=10)

            # Aspa roja sobre el punto del fallo, solo durante la pausa (se quita al reanudar la jugada)
            if f == f1 and xf is not None:
                ax.scatter(side * xf[0], xf[1], marker='X', s=1100, c=ROJO, edgecolors=BLANCO, lw=1.5, zorder=9)

            # Recuadro de la columna derecha
            if f < f1:
                cab, txt = '1 · Screen', 'The screen is set. Watch the defenders.'
            elif f < (circ_ini if circ_ini is not None else (tiro_ini or fin)):
                cab, txt = f'2 · ERROR · {rol}', razon
            elif tiro_ini is not None and f < tiro_ini:
                cab, txt = '3 · Ball circulation', 'The attack keeps the ball with the advantage: the defence does not recover.'
            elif tiro_ini is not None and f < fin:
                cab, txt = '4 · Shot', 'Shot taken from the advantage.'
            else:
                cab, txt = '5 · Outcome', outcome_txt
            temp.append(fig.add_artist(FancyBboxPatch((0.66, 0.70), 0.31, 0.21,
                        boxstyle='round,pad=0.005,rounding_size=0.01', fc=AZUL, ec=NARANJA, lw=3,
                        transform=fig.transFigure, zorder=10)))
            temp.append(fig.text(0.685, 0.875, cab, color=NARANJA, fontsize=20, fontweight='bold', va='center', zorder=11))
            temp.append(fig.text(0.685, 0.79, '\n'.join(textwrap.wrap(txt, 46)), color=BLANCO, fontsize=14,
                                 va='center', zorder=11, linespacing=1.4))

            # Panel de datos
            temp.append(fig.add_artist(FancyBboxPatch((0.66, 0.52), 0.31, 0.15,
                        boxstyle='round,pad=0.005,rounding_size=0.01', fc=PANEL, ec=LINEA, lw=2,
                        transform=fig.transFigure, zorder=9)))
            t_now = (f - f0) / FPS_ORIG
            filas = [(0.0, 'Screen set', 'pick'), (t_fallo, 'Failure', rol), (t_fin, 'Result', veredicto)]
            y = 0.645
            for t, etiqueta, detalle in filas:
                if t_now + 1e-9 < t:
                    break
                temp.append(fig.text(0.685, y, f'{t:4.1f} s', color=NARANJA, fontsize=15, fontweight='bold', va='center', zorder=11))
                temp.append(fig.text(0.765, y, f'{etiqueta}: {detalle}', color=BLANCO, fontsize=15, va='center', zorder=11))
                y -= 0.045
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
    f2 = max(f2, f1 + FPS_ORIG)
    # Hasta el tiro y su resultado: fin del evento de tiro (endFrame) si la acción llega a tiro
    tiro = next((s for s in ev.get('shots', []) if s.get('id') == fila.get('tiro')), None)
    if tiro is not None and tiro.get('endFrame') is not None:
        f2 = max(f2, int(tiro['endFrame']))
    frames = list(range(f0, f2 + 1))
    tr = leer_tracking(buscar(tr_dir, f'{game}_tracking_data*.jsonl.gz'), frames)
    marcas = marcas_de(p, fila)
    side = 1 if tr[f0].get(int(p['ballhandlerId']), (0, 0))[0] >= 0 else -1
    resp_id = resolver_resp_id(p, fila, resp)
    titulo = EN.get(motivo, motivo)
    if fila.get('f3_motivo') == 'canasta':
        veredicto = 'shot made'
        outcome_txt = "Defence out of position: the defender cannot contest the shot."
    else:
        veredicto = str(fila.get('f3_motivo'))
        outcome_txt = veredicto
    tiro_ini = int(tiro['startFrame']) if tiro is not None and tiro.get('startFrame') is not None else None
    clip(tr, frames, marcas, side, p, resp_id, f1, titulo, RESP_NOMBRE.get(resp, resp),
         RAZON.get(titulo, DEFAULT_RAZON), veredicto, ruta, outcome_txt=outcome_txt, tiro_ini=tiro_ini)
    print('ok', ruta, 'partido', game, 'pick', fila['pick'])


if __name__ == '__main__':
    os.makedirs('/home/claude/resultados_marco/pizarra', exist_ok=True)
    main('/mnt/user-data/uploads', '/home/claude/tr_scratch', '/home/claude/resultados_marco/shows_roles_fases.csv',
         '/home/claude/resultados_marco/pizarra/test_bal_F1_pase_limpio_v5.mp4')
