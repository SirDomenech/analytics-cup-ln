"""A short video (MP4) per combination of responsible role + failure reason, from the tracking.

Each clip shows the action at 25 fps in three parts, with English texts:
  1 · Screen      (from the screen to the failure)
  2 · Error       (from the first failure: orange ring on the responsible role)
  3 · Result      (until the end of the action)

Usage:
    python3 -I jugadas_video.py <events_folder> <tracking_folder> <shows_roles_fases.csv> <output_folder>
"""
import json
import os
import sys
from collections import defaultdict

import matplotlib
matplotlib.use('Agg')
import matplotlib.animation as animation  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marco_pipeline import buscar, leer_tracking  # noqa: E402
from jugadas_ejemplo import EN, FONDO, NARANJA, RESP_NOMBRE, marcas_de, pintar  # noqa: E402

RESULTADO_EN = {
    'canasta': 'basket',
    'falta': 'foul',
    'tiro fallado': 'missed shot',
    'rebote ofensivo': 'offensive rebound',
    'rebote defensivo': 'defensive rebound',
}
ROL_CLAVE = {'bal': 'ballhandlerDefId', 'bloq': 'screenerDefId', 'next': 'next', 'gk': 'goalkeeper',
             'last': 'last', 'sin_rol': 'sin_rol'}
FPS = 25


def resolver_resp_id(p, fila, resp):
    clave = ROL_CLAVE.get(resp)
    if clave is None:
        return None
    if clave in p and p[clave] is not None:
        return int(p[clave])
    v = fila.get(clave)
    return int(v) if pd.notna(v) else None


def elegir_casos(d):
    """One action per combination (responsible role, reason); prefers those with a final outcome."""
    f = d[d.primer_motivo.notna()].copy()
    casos = []
    for (resp, motivo), sub in f.groupby(['primer_responsable', 'primer_motivo']):
        con_final = sub[sub.f3_motivo.notna()]
        casos.append((resp, motivo, (con_final if len(con_final) else sub).iloc[0]))
    return casos


def clip(tr, frames, marcas, resp_id, f1, titulo, responsable, resultado, ruta):
    fig = plt.figure(figsize=(9.6, 5.4), dpi=100, facecolor=FONDO)
    ax = fig.add_axes([0.02, 0.10, 0.96, 0.78])
    fig.text(0.04, 0.93, titulo, color='#ffffff', fontsize=15, fontweight='bold', va='center')
    cap = fig.text(0.04, 0.035, '', color='#fd6a0f', fontsize=13, fontweight='bold', va='center')
    sub = fig.text(0.04, 0.085, '', color='#B3B3B3', fontsize=11, va='center')
    writer = animation.FFMpegWriter(fps=FPS, bitrate=2200, codec='libx264',
                                    extra_args=['-pix_fmt', 'yuv420p', '-movflags', '+faststart'])
    fin = frames[-1]
    with writer.saving(fig, ruta, dpi=100):
        for f in frames:
            ax.clear()
            pintar(ax, tr[f], marcas, resp_id if f >= f1 else None, '')
            if f >= f1 and resp_id in tr[f]:
                x, y = tr[f][resp_id]
                dx = -9 if x > 20 else 4
                dy = -7 if y > 0 else 5
                ax.annotate('ERROR', xy=(x, y), xytext=(x + dx, y + dy), color=NARANJA, fontsize=11,
                            fontweight='bold', arrowprops=dict(arrowstyle='->', color=NARANJA, lw=1.6), zorder=8)
            if f < f1:
                cap.set_text('1 · Screen')
                sub.set_text('The show is set. Watch the ball handler and the screener.')
            elif f < fin - FPS:
                cap.set_text(f'2 · Error: {responsable}')
                sub.set_text('The ringed defender is the first to fail.')
            else:
                cap.set_text(f'3 · Result: {resultado}')
                sub.set_text('End of the action.')
            writer.grab_frame()
    plt.close(fig)


def clips(ev_dir, tr_dir, csv_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    d = pd.read_csv(csv_path)
    casos = elegir_casos(d)
    print(f'{len(casos)} combinaciones rol + motivo')

    # Group by game to read the tracking only once
    por_partido = defaultdict(list)
    for resp, motivo, fila in casos:
        por_partido[int(fila['game'])].append((resp, motivo, fila))

    resumen = []
    for game, lista in por_partido.items():
        ev = json.load(open(buscar(ev_dir, f'{game}_dynamic_events*.json')))
        picks = {x['id']: x for x in ev['picks']}
        print(f'partido {game}: {len(lista)} clips', flush=True)
        for resp, motivo, fila in lista:
            p = picks[fila['pick']]
            f0 = int(fila['frame'])
            f1 = int(fila['primer_frame']) if pd.notna(fila['primer_frame']) else f0 + 25
            f2 = int(fila['f2_fin_frame']) if pd.notna(fila['f2_fin_frame']) else f1 + 50
            f2 = min(max(f2, f1 + FPS), f1 + 6 * FPS)     # clips de 4 a 8 s
            frames = list(range(f0, f2 + 1))
            tr = leer_tracking(buscar(tr_dir, f'{game}_tracking_data*.jsonl.gz'), frames)
            marcas = marcas_de(p, fila)
            resp_id = resolver_resp_id(p, fila, resp)
            resultado_raw = fila.get('f3_motivo')
            resultado = RESULTADO_EN.get(resultado_raw, 'no final result recorded') if pd.notna(resultado_raw) else 'no final result recorded'
            titulo = EN.get(motivo, motivo)
            nombre = f"{resp}_{motivo}".replace(':', '').replace(' ', '_').replace('(', '').replace(')', '')
            nombre = nombre.replace('ñ', 'n').replace('ó', 'o').replace('á', 'a').replace('é', 'e').replace('í', 'i').replace('ú', 'u')
            ruta = os.path.join(out_dir, f'{nombre}.mp4')
            clip(tr, frames, marcas, resp_id, f1, titulo, RESP_NOMBRE.get(resp, resp), resultado, ruta)
            resumen.append(dict(responsable=resp, responsable_en=RESP_NOMBRE.get(resp, resp), motivo=motivo,
                                motivo_en=titulo, partido=game, pick=fila['pick'], resultado=resultado, archivo=ruta))
            print('  ok', nombre, flush=True)
    pd.DataFrame(resumen).to_csv(os.path.join(out_dir, 'clips.csv'), index=False)
    print(f'{len(resumen)} clips en {out_dir}')


if __name__ == '__main__':
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    clips(*sys.argv[1:5])
