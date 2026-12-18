"""Clips en media pista de baloncesto (LN Data): acción, marcas tácticas y recuadro que señala el error o el acierto.

Por cada combinación rol + motivo de fallo, un MP4 con:
  - Media pista (solo la mitad donde está el aro de la acción), sobre fondo negro.
  - Marcas tácticas: línea de bloqueo (discontinua), trayectoria del balón y anillo sobre el jugador señalado.
  - Recuadro lateral con el veredicto: ERROR (naranja) o BIEN HECHO, el rol que lo hace y la razón.
  - Flecha desde el jugador señalado al recuadro.
Además, dos casos bien hechos (acierto) de la CSV.

Uso:
    python3 -I jugadas_media.py <carpeta_eventos> <carpeta_tracking> <shows_roles_fases.csv> <carpeta_salida>
"""
import json
import os
import sys
from collections import defaultdict

import matplotlib
matplotlib.use('Agg')
import matplotlib.animation as animation  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import ConnectionPatch, FancyBboxPatch  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marco_pipeline import HOOP_X, buscar, leer_tracking  # noqa: E402
from jugadas_ejemplo import EN, RESP_NOMBRE, marcas_de  # noqa: E402
from jugadas_video import RESULTADO_EN, elegir_casos, resolver_resp_id  # noqa: E402

NARANJA = '#fd6a0f'
FONDO = '#000000'
PANEL = '#0F0F0F'
TEXTO = '#f2f2f2'
GRIS = '#9a9ea4'
LINEA = '#4a4a4f'
FPS = 25
HALF = 47.0           # longitud de la media pista, en pies (el aro está a 40,76)

# Traducción de la razón del fallo al texto del recuadro (una frase)
RAZON = {
    'Phase 1: clean pass to the screener': 'Clean pass to the screener: the 2-on-2 is lost before the pass out.',
    'Phase 1: ball handler turns the corner and attacks': 'The handler gets past the screen and attacks the rim.',
    'Phase 1: direct pass to the corner': 'Direct pass to the corner: the defence cannot rotate in time.',
    'Phase 1: pass behind the defence': 'Pass behind the defence: the last defender is beaten.',
    'Phase 1: his man catches and shoots or gets past him': 'His man catches and shoots or gets past him.',
}
DEFAULT_RAZON = 'This defender is the first to fail the task.'


def mitad(x, side):
    """Coordenadas en las que el aro atacado está a la derecha (x crece hacia el aro)."""
    return x * side


def dibujar_media_pista(ax):
    ax.set_facecolor(FONDO)
    ax.add_patch(plt.Rectangle((0, -25), HALF, 50, fill=False, ec=LINEA, lw=1.4))
    # Zona (pintura) y tiro libre
    ax.add_patch(plt.Rectangle((HALF - 19.0, -8), 19.0, 16, fill=False, ec=LINEA, lw=1.0))
    ax.add_patch(plt.Circle((HALF - 19.0, 0), 6, fill=False, ec=LINEA, lw=0.8, ls='--'))
    # Zona restringida y aro
    ax.add_patch(plt.Circle((HOOP_X, 0), 4, fill=False, ec=LINEA, lw=0.8))
    ax.add_patch(plt.Circle((HOOP_X, 0), 0.75, fill=False, ec=NARANJA, lw=1.4))
    # Línea de triple: arco de 22,15 pies y líneas rectas en las esquinas
    th = np.arcsin(21.65 / 22.15)
    ang = np.linspace(np.pi - th, np.pi + th, 80)
    ax.plot(HOOP_X + 22.15 * np.cos(ang), 22.15 * np.sin(ang), color=LINEA, lw=1.0)
    x0 = HOOP_X + 22.15 * np.cos(np.pi - th)
    ax.plot([x0, HALF], [21.65, 21.65], color=LINEA, lw=1.0)
    ax.plot([x0, HALF], [-21.65, -21.65], color=LINEA, lw=1.0)
    ax.set_xlim(14, HALF + 0.5)
    ax.set_ylim(-26, 26)
    ax.set_aspect('equal')
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)


def pintar_jugadores(ax, pos, marcas, side, resaltado):
    for pid, (x, y) in pos.items():
        if pid == 'ball' or pid not in marcas:
            continue
        xx = mitad(x, side)
        rol, tipo = marcas[pid]
        color = NARANJA if tipo == 'ataque' else '#2b2b2b'
        tcolor = '#000000' if tipo == 'ataque' else '#ffffff'
        ax.scatter(xx, y, s=300, c=color, edgecolors='#ffffff', lw=0.8, zorder=4)
        ax.text(xx, y, rol, ha='center', va='center', fontsize=8, color=tcolor, fontweight='bold', zorder=6)
        if pid in resaltado:
            ax.scatter(xx, y, s=700, facecolors='none', edgecolors=NARANJA, lw=2.4, zorder=5)


def clip_media(tr, frames, marcas, side, ids_resaltados, f1, es_error, titulo, veredicto, jugador_en,
               razon, ruta, pareja_cero):
    fig = plt.figure(figsize=(9.6, 5.4), dpi=100, facecolor=FONDO)
    ax = fig.add_axes([0.03, 0.06, 0.52, 0.88])
    panel_ax = fig.add_axes([0.60, 0.06, 0.37, 0.88])
    panel_ax.set_facecolor(FONDO)
    panel_ax.set_xticks([])
    panel_ax.set_yticks([])
    for sp in panel_ax.spines.values():
        sp.set_visible(False)
    panel_ax.set_xlim(0, 1)
    panel_ax.set_ylim(0, 1)

    fig.text(0.03, 0.965, titulo, color=TEXTO, fontsize=13, fontweight='bold', va='center')
    marca = fig.text(0.03, 0.02, '', color=GRIS, fontsize=10, va='center')
    fin = frames[-1]
    writer = animation.FFMpegWriter(fps=FPS, bitrate=2200, codec='libx264',
                                    extra_args=['-pix_fmt', 'yuv420p', '-movflags', '+faststart'])
    with writer.saving(fig, ruta, dpi=100):
        for f in frames:
            ax.clear()
            panel_ax.clear()
            panel_ax.set_facecolor(FONDO)
            panel_ax.set_xlim(0, 1)
            panel_ax.set_ylim(0, 1)
            panel_ax.set_xticks([])
            panel_ax.set_yticks([])
            for sp in panel_ax.spines.values():
                sp.set_visible(False)
            dibujar_media_pista(ax)
            pos = tr[f]
            # Trayectoria del balón hasta este frame
            trail = [tr[k]['ball'] for k in frames if k <= f and 'ball' in tr[k]]
            if len(trail) > 1:
                tx = [mitad(p[0], side) for p in trail]
                ty = [p[1] for p in trail]
                ax.plot(tx, ty, color='#ffffff', lw=1.0, alpha=0.6, zorder=3)
            # Línea de bloqueo discontinua entre manejador y bloqueador (al inicio)
            if f == frames[0]:
                pass
            ids_visibles = ids_resaltados if (f >= f1 and es_error) or (not es_error and f >= frames[0]) else set()
            pintar_jugadores(ax, pos, marcas, side, ids_visibles)

            # Recuadro y flecha hacia el jugador señalado
            if f < f1:
                marca.set_text('1 · Screen')
                panel_ax.text(0.05, 0.92, 'The screen is set', color=TEXTO, fontsize=13, fontweight='bold', va='top')
                panel_ax.text(0.05, 0.82, 'Watch the ball handler, the screener\nand the two defenders in the zone.',
                              color=GRIS, fontsize=11, va='top')
            else:
                if es_error:
                    marca.set_text(f'2 · Error · {jugador_en}') if f < fin - FPS else marca.set_text(f'3 · Result · {veredicto}')
                    cabecera, color_cab = 'ERROR', NARANJA
                else:
                    marca.set_text('2 · Good defence' if f < fin - FPS else '3 · Result')
                    cabecera, color_cab = 'WELL DONE', NARANJA
                box = FancyBboxPatch((0.03, 0.30), 0.94, 0.56, boxstyle='round,pad=0.01,rounding_size=0.02',
                                     fc=PANEL, ec=color_cab, lw=2.0, transform=panel_ax.transAxes)
                panel_ax.add_patch(box)
                panel_ax.text(0.08, 0.80, cabecera, color=color_cab, fontsize=16, fontweight='bold', va='top')
                panel_ax.text(0.08, 0.68, jugador_en, color=TEXTO, fontsize=13, fontweight='bold', va='top')
                panel_ax.text(0.08, 0.57, razon, color=TEXTO, fontsize=12, va='top', wrap=True)
                panel_ax.text(0.08, 0.40, f'Outcome: {veredicto}', color=GRIS, fontsize=11, va='top')
                # Flecha desde el jugador señalado al recuadro
                if ids_resaltados and pos is not None:
                    pid = next(iter(ids_resaltados))
                    if pid in pos:
                        x, y = pos[pid]
                        cp = ConnectionPatch(xyA=(mitad(x, side), y), coordsA='data', axesA=ax,
                                             xyB=(0.03, 0.58), coordsB='axes fraction', axesB=panel_ax,
                                             arrowstyle='->', color=NARANJA, lw=1.8, mutation_scale=14)
                        fig.add_artist(cp)
            writer.grab_frame()
    plt.close(fig)


def clips(ev_dir, tr_dir, csv_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    d = pd.read_csv(csv_path)
    casos = elegir_casos(d)
    por_partido = defaultdict(list)
    for resp, motivo, fila in casos:
        por_partido[int(fila['game'])].append(('fallo', resp, motivo, fila))
    # Casos bien hechos (acierto), definidos en jugadas_bien.py
    bien = d[(d.f1_exito == 1) & (d.hay_pase_fuera == 0) & d.f2_exito.isna()].head(1)
    full = d[(d.f1_exito == 1) & (d.f2_exito == 1) & (d.f3_exito == 1) & (d.n_ventajas == 0)].head(1)
    for tipo, sub in [('bien_fase1', bien), ('bien_completa', full)]:
        for _, fila in sub.iterrows():
            por_partido[int(fila['game'])].append((tipo, 'bal', None, fila))

    resumen = []
    for game, lista in por_partido.items():
        ev = json.load(open(buscar(ev_dir, f'{game}_dynamic_events*.json')))
        picks = {x['id']: x for x in ev['picks']}
        for tipo, resp, motivo, fila in lista:
            p = picks[fila['pick']]
            f0 = int(fila['frame'])
            if tipo == 'fallo':
                f1 = int(fila['primer_frame']) if pd.notna(fila['primer_frame']) else f0 + 25
                f2 = int(fila['f2_fin_frame']) if pd.notna(fila['f2_fin_frame']) else f1 + 50
                f2 = min(max(f2, f1 + FPS), f1 + 6 * FPS)
            else:
                f1 = f0 + 25
                f2 = f0 + 4 * FPS
            frames = list(range(f0, f2 + 1))
            tr = leer_tracking(buscar(tr_dir, f'{game}_tracking_data*.jsonl.gz'), frames)
            marcas = marcas_de(p, fila)
            # Lado de ataque: el aro atacado es el del lado donde está el manejador en el bloqueo
            bh_id = int(p['ballhandlerId'])
            x_bh = tr[f0].get(bh_id, (0, 0))[0]
            side = 1 if x_bh >= 0 else -1
            if tipo == 'fallo':
                resp_id = resolver_resp_id(p, fila, resp)
                ids = {resp_id} if resp_id is not None else set()
                titulo = EN.get(motivo, motivo)
                veredicto = RESULTADO_EN.get(fila.get('f3_motivo'), 'no final result recorded') \
                    if pd.notna(fila.get('f3_motivo')) else 'no final result recorded'
                jugador_en = RESP_NOMBRE.get(resp, resp)
                razon = RAZON.get(titulo, DEFAULT_RAZON)
                nombre = f"{resp}_{motivo}"
                es_error = True
            else:
                ids = {int(p['ballhandlerDefId'])}
                titulo = ('Well done: the 2-on-2 dies in Phase 1' if tipo == 'bien_fase1'
                          else 'Well done: full defence, no attack advantage')
                veredicto = 'defence wins'
                jugador_en = 'Ball defender'
                razon = ('The ball defender holds the 2-on-2 and the screen dies with no pass out.'
                         if tipo == 'bien_fase1'
                         else 'The defence wins Phases 1, 2 and 3 and the attack gets no advantage.')
                nombre = tipo
                es_error = False
            nombre = nombre.replace(':', '').replace(' ', '_').replace('(', '').replace(')', '')
            for a, b in [('ñ', 'n'), ('ó', 'o'), ('á', 'a'), ('é', 'e'), ('í', 'i'), ('ú', 'u')]:
                nombre = nombre.replace(a, b)
            ruta = os.path.join(out_dir, f'{nombre}.mp4')
            clip_media(tr, frames, marcas, side, ids, f1, es_error, titulo, veredicto, jugador_en, razon,
                       ruta, None)
            resumen.append(dict(tipo=tipo, responsable=resp, motivo=motivo or '', titulo=titulo,
                                partido=game, pick=fila['pick'], veredicto=veredicto, archivo=ruta))
            print('ok', nombre, flush=True)
    pd.DataFrame(resumen).to_csv(os.path.join(out_dir, 'clips_media.csv'), index=False)
    print(f'{len(resumen)} clips en {out_dir}')


if __name__ == '__main__':
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    clips(*sys.argv[1:5])
