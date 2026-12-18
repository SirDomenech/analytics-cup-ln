"""Lote: genera un clip 'pizarra' v5 por cada tipo de fallo (rol responsable + motivo).

Salida: /home/claude/resultados_marco/pizarra_lote/*.mp4 y pizarra_lote/indice.csv
"""
import json
import os
import sys
import traceback

sys.path.insert(0, '/home/claude/resultados_marco')
sys.path.insert(0, '/home/claude/repo_ac2/analisis_marco')

import pandas as pd  # noqa: E402
import pizarra_v5 as v  # noqa: E402
from jugadas_video import elegir_casos, resolver_resp_id, RESULTADO_EN  # noqa: E402
from jugadas_ejemplo import EN, RESP_NOMBRE, marcas_de  # noqa: E402
from marco_pipeline import buscar, leer_tracking  # noqa: E402
from jugadas_media import RAZON, DEFAULT_RAZON  # noqa: E402

OUT_EN = {'rebote defensivo': 'defensive rebound', 'rebote ofensivo': 'offensive rebound',
          'falta en el tiro': 'foul on the shot', 'saque ofensivo': 'ball out (attack)',
          'saque defensivo': 'ball out (defence)', 'sin rebote registrado': 'no rebound recorded'}
EV = '/mnt/user-data/uploads'
TR = '/home/claude/tr_scratch'
CSV = '/home/claude/resultados_marco/shows_roles_fases.csv'
OUT = '/home/claude/resultados_marco/pizarra_lote'
os.makedirs(OUT, exist_ok=True)

d = pd.read_csv(CSV)
casos = [c for c in elegir_casos(d) if c[0] != 'ninguno' and pd.notna(c[2]['primer_frame'])]
print('casos', len(casos), flush=True)

indice = []
ev_cache = {}
for i, (resp, motivo, fila) in enumerate(casos, 1):
    nombre = f"{i:02d}_{resp}.mp4"
    ruta = os.path.join(OUT, nombre)
    try:
        game = int(fila['game'])
        if game not in ev_cache:
            ev_cache[game] = json.load(open(buscar(EV, f'{game}_dynamic_events*.json')))
        ev = ev_cache[game]
        p = next(x for x in ev['picks'] if x['id'] == fila['pick'])
        f0 = int(fila['frame'])
        f1 = int(fila['primer_frame'])
        tiro = None
        if pd.notna(fila.get('tiro')):
            tiro = next((s for s in ev.get('shots', []) if s.get('id') == fila['tiro']), None)
        f2 = int(fila['f2_fin_frame']) if pd.notna(fila['f2_fin_frame']) else f1 + 50
        f2 = max(f2, f1 + v.FPS_ORIG)
        if tiro is not None and tiro.get('endFrame') is not None:
            f2 = max(f2, int(tiro['endFrame']))
        frames = list(range(f0, f2 + 1))
        tr = leer_tracking(buscar(TR, f'{game}_tracking_data*.jsonl.gz'), frames)
        marcas = marcas_de(p, fila)
        side = 1 if tr[f0].get(int(p['ballhandlerId']), (0, 0))[0] >= 0 else -1
        resp_id = resolver_resp_id(p, fila, resp)
        titulo = EN.get(motivo, motivo)
        f3 = fila.get('f3_motivo')
        f3 = None if pd.isna(f3) else str(f3)
        if f3 == 'canasta':
            veredicto = 'shot made'
            outcome = 'Defence out of position: the defender cannot contest the shot.'
        else:
            veredicto = OUT_EN.get(f3, f3) if f3 else 'no final result'
            outcome = veredicto[0].upper() + veredicto[1:]
        tiro_ini = int(tiro['startFrame']) if tiro is not None and tiro.get('startFrame') is not None else None
        v.clip(tr, frames, marcas, side, p, resp_id, f1, titulo, RESP_NOMBRE.get(resp, resp),
               RAZON.get(titulo, DEFAULT_RAZON), veredicto, ruta, outcome_txt=outcome, tiro_ini=tiro_ini)
        estado = 'ok'
    except Exception:
        estado = 'error: ' + traceback.format_exc().splitlines()[-1]
    indice.append(dict(archivo=nombre, responsable=resp, motivo=motivo, titulo=EN.get(motivo, motivo),
                       partido=fila.get('game'), pick=fila.get('pick'), resultado=fila.get('f3_motivo'),
                       estado=estado))
    print(i, nombre, estado, flush=True)

pd.DataFrame(indice).to_csv(os.path.join(OUT, 'indice.csv'), index=False)
print('FIN', flush=True)
