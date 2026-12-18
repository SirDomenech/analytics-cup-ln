"""Analysis following marco_teorico.md: off-ball roles and defensive success by phase in picks with a show.

Usage:
    python marco_pipeline.py <events_folder> <tracking_folder> <output_folder>

<events_folder>: contains {game}_dynamic_events*.json
<tracking_folder>: contains {game}_tracking_data.jsonl.gz (searched recursively)
"""
import glob
import gzip
import json
import math
import os
import sys

import numpy as np
import pandas as pd

GAMES = ['191313', '114086', '114099', '114169', '114234', '114243', '178442', '179612', '184439', '188630']
HOOP_X = 40.76          # pies desde el centro (FIBA: 14 m - 1,575 m)
EMPATE = 1.0            # pies: margen de empate entre defensores
RADIO_REBOTE = 10.0     # pies: zona de rebote alrededor del aro
ANTES = 25              # frames (1 s) antes del bloqueo para decidir el lado de la jugada
RECUP_T = 37            # frames (1.5 s) after the pass out to measure the recovery
BIEN_DEFENDIDO = {'plus', 'blocked'}   # contestLevel de SkillCorner que cuenta como tiro bien defendido en la Fase 1
# Well-defended shot criterion: 'nivel' (plus/blocked), 'nivel_tipo' (also the 2-point average)
# or 'valor' (expected points of the shot below the mean of all shots of the 10 games)
CRITERIO_TIRO = os.environ.get('CRITERIO_TIRO', 'nivel')
XP_MEDIA = None


def es_liberado(sh):
    """Open shot (Phase 2): without opposition (open or light) or an average three, which is worth the same as a light
    (1.08 vs 1.09 expected points per shot)."""
    return sh.get('contested') is False or (sh.get('contestLevel') == 'average' and bool(sh.get('three')))


def bien_defendido(sh):
    if CRITERIO_TIRO == 'valor' and sh.get('shotQuality') is not None:
        return sh['shotQuality'] / 100 * (3 if sh['three'] else 2) < XP_MEDIA
    if CRITERIO_TIRO == 'nivel_tipo' and sh.get('contestLevel') == 'average' and not sh['three']:
        return True
    return sh.get('contestLevel') in BIEN_DEFENDIDO
RECUP_D = 6.0           # feet: the screener's defender must be closer than this to him

# Events that are not an intermediate advantage but the concession of the outcome itself (shot, touch, open shot).
# They are stored to attribute who concedes it, but do not count as an advantage of the offence.
def es_desenlace(m):
    return (m.startswith('cierre') or m.startswith('F2: pierde el 1c1') or m.startswith('F2: tiro liberado')
            or m.startswith('F2: le rebasan'))
ESPACIO = 4.0           # pies: recibe "con espacio" si no hay defensor a menos de esta distancia
PINTURA = {'key', 'ra'}


def buscar(carpeta, patron):
    hits = sorted(glob.glob(os.path.join(carpeta, '**', patron), recursive=True))
    if not hits:
        raise FileNotFoundError(f'No encuentro {patron} en {carpeta}')
    return hits[0]


def leer_tracking(path, frames):
    """Returns {frame: {playerId: (x, y)}} only for the requested frames."""
    frames = set(frames)
    out = {}
    with gzip.open(path, 'rt') as f:
        for line in f:
            # 'frameIdx' is the first key: avoids parsing the whole JSON
            i = int(line[13:line.index(',')])
            if i not in frames:
                continue
            fr = json.loads(line)
            pos = {}
            for p in fr.get('homePlayers', []) + fr.get('awayPlayers', []):
                pos[p['playerId']] = (p['xyz'][0], p['xyz'][1])
            b = fr.get('ball') or {}
            if b.get('xyz'):
                pos['ball'] = (b['xyz'][0], b['xyz'][1])
            out[i] = pos
    return out


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def dist_segmento(p, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / l2))
    return dist(p, (ax + t * dx, ay + t * dy))


def elegir(cands, clave, aro):
    """Minimum by `clave` (key); if tied (< EMPATE feet), the one closest to the hoop wins."""
    cands = sorted(cands, key=clave)
    mejor = cands[0]
    empatados = [c for c in cands if clave(c) - clave(mejor) < EMPATE]
    return min(empatados, key=lambda c: c['d_aro'])


ESQUINA_X = 32.0   # feet from the centre: within ~14 feet of the baseline
ESQUINA_Y = 17.0   # pies desde el eje largo: por fuera de la zona, pegado a la banda


def en_esquina(p, sgn):
    """Tracking position in a corner of the half court attacked by `sgn`."""
    return p[0] * sgn >= ESQUINA_X and abs(p[1]) >= ESQUINA_Y


def es_esquina(region):
    return region is not None and 'corner' in region


# ---------------------------------------------------------------------------
# Roles
# ---------------------------------------------------------------------------

def asignar_roles(pick, pos, emparejados, pos_pre=None):
    H, S = pick['ballhandlerId'], pick['screenerId']
    if H not in pos or S not in pos:
        return None
    pH, pS = pos[H], pos[S]
    # Events are normalised (offence always towards negative x); the tracking is not.
    # The hoop is taken from the tracking: that of the half court where the ball handler is.
    sgn = 1 if pH[0] >= 0 else -1
    aro = (sgn * HOOP_X, 0.0)
    # Side of the play: where the ball handler would go when using the screen,
    # i.e. the side (across the court) on which the screener is relative to the ball handler.
    # Measured 1 s before the contact: at the screen frame the ball handler is already almost on the line
    # and tracking noise could flip the side.
    ref = pos_pre if pos_pre and H in pos_pre and S in pos_pre else pos
    lado = 1 if ref[S][1] - ref[H][1] >= 0 else -1

    excl = {pick['ballhandlerDefId'], pick['screenerDefId']}
    defs = []
    for d, atac in emparejados.items():
        if d in excl or d not in pos:
            continue
        pd_ = pos[d]
        defs.append(dict(id=d, atac=atac, pos=pd_,
                         d_aro=dist(pd_, aro),
                         lado_jugada=(pd_[1] - pH[1]) * lado > 0,
                         d_atac_bola=dist(pos[atac], pH) if atac in pos else np.inf,
                         d_caida=dist_segmento(pd_, pS, aro),
                         atac_esquina=atac in pos and en_esquina(pos[atac], sgn)))
    if len(defs) != 3:
        return None

    roles = {}
    restantes = list(defs)
    # Next: side of the play and his attacker is not in a corner
    fuertes = [d for d in restantes if d['lado_jugada'] and not d['atac_esquina']]
    if fuertes:
        nxt = elegir(fuertes, lambda d: d['d_atac_bola'], aro)
        roles['next'] = nxt['id']
        roles['next_atac'] = nxt['atac']
        restantes.remove(nxt)
    gk = elegir(restantes, lambda d: d['d_caida'], aro)
    roles['goalkeeper'] = gk['id']
    roles['gk_atac'] = gk['atac']
    restantes.remove(gk)
    last = min(restantes, key=lambda d: d['d_aro'])
    roles['last'] = last['id']
    roles['last_atac'] = last['atac']
    restantes.remove(last)
    roles['sin_rol'] = restantes[0]['id'] if restantes else None
    roles['sin_rol_atac'] = restantes[0]['atac'] if restantes else None
    roles['lado'] = lado
    roles['aro'] = aro
    return roles


# ---------------------------------------------------------------------------
# Phases
# ---------------------------------------------------------------------------

def linea_tiempo(ev, poss_id):
    items = []
    for p in ev['passes']:
        if p['possessionId'] == poss_id:
            items.append(('pass', p['startFrame'], p))
    for s in ev['shots']:
        if s['possessionId'] == poss_id:
            items.append(('shot', s['startFrame'], s))
    for t in ev['turnovers']:
        if t['possessionId'] == poss_id:
            items.append(('to', t['frame'], t))
    for d in ev['drives']:
        if d['possessionId'] == poss_id:
            items.append(('drive', d['startFrame'], d))
    for k in ev['picks']:
        if k['possessionId'] == poss_id:
            items.append(('pick', k['frame'], k))
    return sorted(items, key=lambda x: x[1])


def primera_accion(tl, desde, jugador):
    """First action of the player with the ball from `desde` (from): shot, pass, turnover or drive."""
    for tipo, fr, e in tl:
        if fr < desde:
            continue
        if tipo == 'shot' and e['shooterId'] == jugador:
            return tipo, fr, e
        if tipo == 'pass' and e['passerId'] == jugador:
            return tipo, fr, e
        if tipo == 'to' and e.get('turnedOverId') == jugador:
            return tipo, fr, e
        if tipo == 'drive' and e['ballhandlerId'] == jugador and e.get('blowby'):
            return tipo, fr, e
    return None, None, None


def esquina_del_lado(pase, lado):
    """Pass received in the corner on the side of the play.
    receiverLoc comes from an event: its y axis is inverted relative to the tracking."""
    loc = pase['receiverLoc']
    return es_esquina(pase['receiverRegion']) and loc is not None and -loc[1] * lado > 0


def fase1(pick, tl, lado, yH):
    H, S, f0 = pick['ballhandlerId'], pick['screenerId'], pick['frame']
    for tipo, fr, e in tl:
        if fr <= f0:
            continue
        if tipo == 'pick':
            return dict(f1_exito=1, f1_motivo='A: 2c2 muere (nueva acción)', pase_fuera=None, f1_fin=fr)
        if tipo == 'shot' and e['shooterId'] in (H, S) and bien_defendido(e):
            # Contested shot: the defence has done its job (forces a hard shot)
            return dict(f1_exito=1, f1_motivo='A: tiro contestado en 2c2', pase_fuera=None, f1_fin=fr)
        if tipo == 'shot' and e['shooterId'] in (H, S):
            return dict(f1_exito=0, f1_motivo='finaliza en 2c2', pase_fuera=None, f1_fin=fr)
        if tipo == 'to':
            return dict(f1_exito=1, f1_motivo='A: pérdida', pase_fuera=None, f1_fin=fr)
        if tipo == 'pass' and e['passerId'] in (H, S):
            if not e['complete']:
                return dict(f1_exito=1, f1_motivo='A: pase fallado', pase_fuera=None, f1_fin=fr)
            if e['receiverId'] in (H, S):
                continue
            # Pass out of the 2-on-2: the first action of the receiver is evaluated
            R = e['receiverId']
            t, fa, a = primera_accion(tl, e['endFrame'], R)
            if t == 'shot' and bien_defendido(a):
                res = (1, 'B: receptor tira contestado')
            elif t == 'shot':
                res = (0, 'B: receptor tira')
            elif t == 'drive':
                res = (0, 'B: receptor rebasa')
            elif t == 'pass':
                if a['receiverId'] == S:
                    res = (0, 'B: triangula con el bloqueador')
                elif esquina_del_lado(a, lado):
                    res = (0, 'B: pase a la esquina del lado')
                elif a['receiverId'] == H:
                    res = (1, 'B: vuelve al manejador')
                else:
                    res = (1, 'B: pase a otro (Fase 2)')
            else:
                res = (1, 'B: receptor sin acción')
            return dict(f1_exito=res[0], f1_motivo=res[1], pase_fuera=e,
                        receptor_accion=t, receptor_frame=fa, f1_fin=e['endFrame'])
    fin = max(fr for _, fr, _ in tl) if tl else f0
    return dict(f1_exito=1, f1_motivo='A: fin de posesión', pase_fuera=None, f1_fin=fin)


def fase2(pick, tl, ev, pase):
    H = pick['ballhandlerId']
    f_ini = pase['startFrame']
    f_fin = None
    motivo = 'fin de posesión'
    for tipo, fr, e in tl:
        if fr <= f_ini:
            continue
        if tipo in ('shot', 'to'):
            f_fin, motivo = fr, ('tiro' if tipo == 'shot' else 'pérdida')
            break
        if tipo == 'pick':
            f_fin, motivo = fr, 'nueva acción'
            break
        if tipo == 'pass' and e['complete']:
            if e['receiverId'] == H:
                f_fin, motivo = e['endFrame'], 'vuelve al manejador'
                break
            if es_esquina(e['receiverRegion']):
                t, _, a = primera_accion(tl, e['endFrame'], e['receiverId'])
                continuacion = (t in ('shot', 'drive')) or (
                    t == 'pass' and a['receiverRegion'] in PINTURA)
                if not continuacion:
                    f_fin, motivo = e['endFrame'], 'esquina sin continuación'
                    break
    if f_fin is None:
        f_fin = max(fr for _, fr, _ in tl) if tl else f_ini
    poss = pick['possessionId']
    toque = any(t['possessionId'] == poss and f_ini <= t['startFrame'] <= f_fin
                and PINTURA & set(t.get('regionsIn') or []) for t in ev['touches'])
    toque = toque or any(p['possessionId'] == poss and f_ini <= p['startFrame'] <= f_fin
                         and p['complete'] and p['receiverRegion'] in PINTURA for p in ev['passes'])
    # Open shot within the phase (see es_liberado)
    liberado = any(sh['possessionId'] == poss and f_ini <= sh['startFrame'] <= f_fin
                   and es_liberado(sh) for sh in ev['shots'])
    return dict(f2_exito=int(not (toque or liberado)), f2_toque=int(toque), f2_liberado=int(liberado),
                f2_fin=motivo, f2_frames=(f_ini, f_fin))


def primer_tiro(pick, tl):
    for tipo, fr, e in tl:
        if fr <= pick['frame']:
            continue
        if tipo == 'pick':
            return None
        if tipo == 'shot':
            return e
    return None


def fase3(tiro, ev, def_team):
    if tiro['outcome']:
        return 0, 'canasta'
    if tiro['fouled']:
        return None, 'falta en el tiro'
    for r in ev['rebounds']:
        if r.get('shotId') == tiro['id']:
            if r.get('defensive') or r.get('teamId') == def_team:
                return 1, ('rebote defensivo' if r.get('rebounded') else 'saque defensivo')
            return 0, ('rebote ofensivo' if r.get('rebounded') else 'saque ofensivo')
    return None, 'sin rebote registrado'


# ---------------------------------------------------------------------------
# Tasks per role in Phase 1
# ---------------------------------------------------------------------------

def recibe_en_pintura(ev, pase):
    """The receiver receives inside the paint. We look at where his touch starts (more reliable than the region
    of the pass event: e.g. a baseline cut that SkillCorner places in the short corner)."""
    if pase['receiverRegion'] in PINTURA:
        return True
    for t in ev['touches']:
        if (t['playerId'] == pase['receiverId'] and t['possessionId'] == pase['possessionId']
                and pase['endFrame'] - 2 <= t['startFrame'] <= pase['endFrame'] + 12):
            return bool(PINTURA & set((t.get('regionsIn') or [])[:1]))
    return False


def espacio_recepcion(ev, pase):
    """Distance of the receiver to his closest defender at reception (None if not recorded)."""
    for t in ev['touches']:
        if (t['playerId'] == pase['receiverId'] and t['possessionId'] == pase['possessionId']
                and pase['endFrame'] - 2 <= t['startFrame'] <= pase['endFrame'] + 12):
            if t.get('location') and t.get('closestDefLoc'):
                return dist(t['location'], t['closestDefLoc'])
            return None
    return None


def fin_balon_2c2(f1):
    """Last frame in which the ball is in the 2-on-2: the start of the pass out, or the end of Phase 1."""
    return f1['pase_fuera']['startFrame'] if f1['pase_fuera'] is not None else f1['f1_fin']


def tareas_f1(pick, roles, f1, tl, ev):
    """Phase 1 failures with the moment they occur: list of (frame, role, reason).
    The screener's defender is completed later with the tracking (line crossing)."""
    H, S, f0 = pick['ballhandlerId'], pick['screenerId'], pick['frame']
    f_fin = fin_balon_2c2(f1)
    pases = [e for t, fr, e in tl
             if t == 'pass' and f0 < fr <= f_fin and e['passerId'] in (H, S) and e['complete']]
    al_bloq = [e for e in pases if e['passerId'] == H and e['receiverId'] == S]
    libre = [e for e in al_bloq if (espacio_recepcion(ev, e) or 0) > ESPACIO]
    evs = []
    for e in libre:
        evs.append((e['startFrame'], 'bal', 'F1: pase limpio al bloqueador'))
        if recibe_en_pintura(ev, e):
            evs.append((e['startFrame'], 'gk', 'F1: el bloqueador recibe solo en la pintura'))
    # They beat the ball defender (blowby): recorded, but it is neither an advantage nor a failure. In this sample
    # it almost never ends in anything (11 of 12 actions without points; negative PoA), so it is excluded.
    rebasan = sum(1 for t, fr, e in tl if t == 'drive' and f0 < fr <= f_fin and e['ballhandlerId'] == H
                  and e.get('blowby'))
    for e in pases:
        if e['receiverId'] != S and recibe_en_pintura(ev, e):
            evs.append((e['startFrame'], 'last', 'F1: pase a la espalda'))
    out = dict(pase_bloq=int(bool(al_bloq)), rebasan_bal=int(rebasan > 0),
               _bloq_pase=min([e['startFrame'] for e in al_bloq], default=None),
               _bloq_drive=min([fr for t, fr, e in tl if t == 'drive' and f0 < fr <= f_fin
                                and e['ballhandlerId'] == H and e.get('category') == 'pick'], default=None))
    if 'next' in roles:
        na = roles['next_atac']
        esq = [e for e in pases if esquina_del_lado(e, roles['lado']) and e['receiverId'] != na]
        for e in esq:
            evs.append((e['startFrame'], 'next', 'F1: pase directo a la esquina'))
        pf = f1['pase_fuera']
        if pf is not None and pf['receiverId'] == na and f1.get('receptor_accion') in ('shot', 'drive'):
            evs.append((f1['receptor_frame'], 'next', 'F1: su atacante recibe y tira o le rebasa'))
        out['t_next_esquina'] = int(bool(esq))
    # Close of Phase 1 (only for the first responsible; does not count in each role's failure rate)
    mot = f1['f1_motivo']
    pf = f1['pase_fuera']
    atac_rol = {roles.get('next_atac'): 'next', roles['gk_atac']: 'gk', roles['last_atac']: 'last',
                roles.get('sin_rol_atac'): 'sin_rol'}
    if mot == 'finaliza en 2c2':
        tiro = next((e for t, fr, e in tl if t == 'shot' and f0 < fr <= f1['f1_fin'] and e['shooterId'] in (H, S)), None)
        if tiro is not None:
            if tiro['shooterId'] == H:
                evs.append((tiro['startFrame'], 'bloq', 'cierre F1: rompen el bloqueo y tira el manejador'))
            else:
                evs.append((tiro['startFrame'], 'gk', 'cierre F1: tiro en la continuación del bloqueador'))
    elif mot == 'B: receptor tira' and pf is not None and pf['receiverId'] != roles.get('next_atac'):
        loc = pf['receiverLoc']
        lado_jugada = loc is not None and -loc[1] * roles['lado'] > 0
        if not lado_jugada:
            rol = 'last'
        elif 'next' in roles:
            rol = 'next'
        else:
            rol = atac_rol.get(pf['receiverId'], 'sin_rol')
        evs.append((f1['receptor_frame'], rol, 'cierre F1: tira el receptor del pase ' +
                    ('hacia el lado de la jugada' if lado_jugada else 'a la espalda')))
    elif mot == 'B: triangula con el bloqueador':
        evs.append((f1['receptor_frame'], 'bloq', 'cierre F1: triangulan con el bloqueador'))
    elif mot == 'B: pase a la esquina del lado' and 'next' not in roles:
        _, _, a = primera_accion(tl, pf['endFrame'], pf['receiverId'])
        evs.append((f1['receptor_frame'], atac_rol.get(a['receiverId'], 'sin_rol'),
                    'cierre F1: pase a la esquina sin Next'))
    out['_ev1'] = evs
    return out


def pintura_a_bote(ev, poss, jugador, a, b):
    """The player enters the paint dribbling: a touch of his that starts outside the zone,
    has dribbles and goes through it."""
    for t in ev['touches']:
        if (t['possessionId'] == poss and t['playerId'] == jugador and a <= t['startFrame'] <= b
                and (t.get('numDribbles') or 0) > 0
                and PINTURA & set(t.get('regionsIn') or [])
                and not PINTURA & set((t.get('regionsIn') or [])[:1])):
            return True
    return False


def primer_toque_pintura_a_bote(ev, tl, poss, jugador, a, b):
    """Frame in which the player loses the 1-on-1: enters the paint dribbling, or with a recorded
    drive even if the touch has 0 dribbles. None if it does not happen."""
    if jugador is None or (isinstance(jugador, float) and np.isnan(jugador)):
        return None
    jugador = int(jugador)
    frs = []
    toques = [t for t in ev['touches'] if t['possessionId'] == poss and t['playerId'] == jugador
              and a <= t['startFrame'] <= b and PINTURA & set(t.get('regionsIn') or [])]
    for t in toques:
        if (t.get('numDribbles') or 0) > 0 and not PINTURA & set((t.get('regionsIn') or [])[:1]):
            frs.append(t['startFrame'])
    if toques:
        frs += [fr for k, fr, d in tl if k == 'drive' and a <= fr <= b and d['ballhandlerId'] == jugador]
    return min(frs, default=None)


def tareas_f2(pick, roles, f2, tl, ev):
    """Phase 2 failures with the moment they occur. What needs tracking is completed later."""
    H, S, poss = pick['ballhandlerId'], pick['screenerId'], pick['possessionId']
    a, b = f2['f2_frames']
    pases = [e for t, fr, e in tl if t == 'pass' and a <= fr <= b and e['complete']]
    solo = lambda e: (espacio_recepcion(ev, e) or 0) > ESPACIO
    toca = lambda j: any(t['possessionId'] == poss and t['playerId'] == j and a <= t['startFrame'] <= b
                         and PINTURA & set(t.get('regionsIn') or []) for t in ev['touches'])
    atac = {'bal': H, 'bloq': S, 'next': roles.get('next_atac'), 'gk': roles['gk_atac'],
            'last': roles['last_atac'], 'sin_rol': roles.get('sin_rol_atac') if roles.get('sin_rol') else None}
    evs = []
    # Screener's defender: the screener receives alone
    for e in pases:
        if e['receiverId'] == S and solo(e):
            evs.append((e['startFrame'], 'bloq', 'F2: el bloqueador recibe solo'))
    # Hold the 1-on-1 (everyone)
    for rol, j in atac.items():
        if rol == 'next' and 'next' not in roles:
            continue
        fr = primer_toque_pintura_a_bote(ev, tl, poss, j, a, b)
        if fr is not None:
            evs.append((fr, rol, 'F2: pierde el 1c1 (su atacante toca la pintura)'))
    # Open shot: the shooter's defender
    for sh in ev['shots']:
        if sh['possessionId'] == poss and a <= sh['startFrame'] <= b and es_liberado(sh):
            for rol, j in atac.items():
                if j is not None and not (isinstance(j, float) and np.isnan(j)) and int(j) == sh['shooterId']:
                    evs.append((sh['startFrame'], rol, 'F2: tiro liberado de su atacante'))
    # Last: his attacker receives in the opposite corner and beats him
    la = roles['last_atac']
    for e in pases:
        if (e['receiverId'] == la and es_esquina(e['receiverRegion']) and e['receiverLoc'] is not None
                and -e['receiverLoc'][1] * roles['lado'] < 0):
            frs = [fr for k, fr, d in tl if k == 'drive' and a <= fr <= b and d['ballhandlerId'] == la
                   and d.get('blowby')]
            if frs:
                evs.append((min(frs), 'last', 'F2: le rebasan en la esquina contraria'))
    # Goalkeeper: 1-on-1 in the corner
    esq = [e for e in pases if es_esquina(e['receiverRegion'])]
    gk_esq = False
    for e in esq:
        t, fa, acc = primera_accion(tl, e['endFrame'], e['receiverId'])
        if t == 'drive' or (t == 'shot' and es_liberado(acc)):
            evs.append((fa, 'gk', 'F2: pierde el 1c1 en la esquina'))
            gk_esq = True
    out = dict(
        pase_interior=int(any(recibe_en_pintura(ev, e) and e.get('passerRegion') not in PINTURA for e in pases)),
        t2_gk_esquina=int(gk_esq) if esq else None,
        _ev2=evs,
        # roll: assigned with the tracking (before or after the screener's defender recovers)
        _interiores=[e['endFrame'] for e in pases
                     if recibe_en_pintura(ev, e) and e.get('passerRegion') not in PINTURA],
        # passes of the ball handler that end in a paint touch (attributed according to Phase 1)
        _pases_H=[(e['startFrame'], e.get('passerRegion') in PINTURA) for e in pases
                  if e['passerId'] == H and toca(e['receiverId'])],
    )
    return out


MARGEN_LINEA = float(os.environ.get('MARGEN_LINEA', 0))  # pies, por ruido del tracking


VENTANA_AYUDA = 50       # frames (2 s) tras la ventaja para ver si obliga a ayudar
AYUDA_D = 6.0


def hay_ayuda(TR, objetivo, ayudas, f0, f1):
    """Some defender from outside the 2-on-2 gets within AYUDA_D of the target attacker between f0 and f1."""
    for fi in range(f0, f1 + 1):
        P = TR.get(fi)
        if P and objetivo in P and any(d in P and dist(P[d], P[objetivo]) < AYUDA_D for d in ayudas):
            return True
    return False


def cruce_linea(TR, f0, f_fin, yS0, lado, H):
    """First frame in which the ball handler, with the ball, crosses the vertical line of the screen towards the side
    of the screen. None if he does not cross it; NaN if there is no tracking."""
    frs = [f for f in range(f0, f_fin + 1) if f in TR and H in TR[f]]
    if not frs:
        return float('nan')
    for f in frs:
        if (TR[f][H][1] - yS0) * lado > MARGEN_LINEA:
            return f
    return None


def main(ev_dir, tr_dir, out_dir):
    global XP_MEDIA
    os.makedirs(out_dir, exist_ok=True)
    # Mean expected points of all shots of the 10 games (reference of the 'valor' criterion)
    xps = [sh['shotQuality'] / 100 * (3 if sh['three'] else 2) for g in GAMES
           for sh in json.load(open(buscar(ev_dir, f'{g}_dynamic_events*.json')))['shots'] if sh.get('shotQuality') is not None]
    XP_MEDIA = float(np.mean(xps))
    filas = []
    for g in GAMES:
        n_prev = len(filas)
        ev = json.load(open(buscar(ev_dir, f'{g}_dynamic_events*.json')))
        shows = [p for p in ev['picks'] if p['scrDefType'] == 'show']
        tiros = {}
        for p in shows:
            tl = linea_tiempo(ev, p['possessionId'])
            tiros[p['id']] = (tl, primer_tiro(p, tl))
        frames = {p['frame'] for p in shows} | {p['frame'] - ANTES for p in shows} | {t['startFrame'] for _, t in tiros.values() if t}
        trk = buscar(tr_dir, f'{g}_tracking_data*.jsonl.gz')
        TR = leer_tracking(trk, frames)
        ventanas = {}
        recup = {}
        aprov = {}

        for p in shows:
            tl, tiro = tiros[p['id']]
            pos = TR.get(p['frame'], {})
            emp = {m['defPlayerId']: m['offPlayerId'] for m in ev['matchups']
                   if m['startFrame'] <= p['frame'] <= m['endFrame']}
            roles = asignar_roles(p, pos, emp, TR.get(p['frame'] - ANTES))
            fila = dict(game=g, pick=p['id'], possession=p['possessionId'], frame=p['frame'],
                        bhrDefType=p['bhrDefType'], roles_ok=roles is not None)
            if roles:
                fila.update(next=roles.get('next'), goalkeeper=roles['goalkeeper'], last=roles['last'],
                            sin_rol=roles['sin_rol'], sin_next='next' not in roles, lado=roles['lado'],
                            next_atac=roles.get('next_atac'), gk_atac=roles['gk_atac'],
                            last_atac=roles['last_atac'], sin_rol_atac=roles.get('sin_rol_atac'))
                yH = pos[p['ballhandlerId']][1]
                f1 = fase1(p, tl, roles['lado'], yH)
                fila.update(f1_exito=f1['f1_exito'], f1_motivo=f1['f1_motivo'],
                            hay_pase_fuera=f1['pase_fuera'] is not None)
                fila.update(tareas_f1(p, roles, f1, tl, ev))
                # while the ball handler has the ball: until his first pass or the end of Phase 1
                fin_H = min([fr for t, fr, e in tl if t == 'pass' and fr > p['frame']
                             and e['passerId'] == p['ballhandlerId']] + [fin_balon_2c2(f1)])
                ventanas[len(filas)] = (p['frame'], fin_H, pos[p['screenerId']][1], roles['lado'],
                                        p['ballhandlerId'])
                ayudas = [x for x in (roles.get('next'), roles['goalkeeper'], roles['last'], roles['sin_rol'])
                          if x is not None and x == x]
                aprov[len(filas)] = (p['screenerId'], ayudas, fin_balon_2c2(f1))
                if f1['pase_fuera'] is not None:
                    f2 = fase2(p, tl, ev, f1['pase_fuera'])
                    fila.update(f2_exito=f2['f2_exito'], f2_toque=f2['f2_toque'], f2_liberado=f2['f2_liberado'],
                                f2_fin=f2['f2_fin'],
                                f2_ini=f2['f2_frames'][0], f2_fin_frame=f2['f2_frames'][1])
                    fila.update(tareas_f2(p, roles, f2, tl, ev))
                    recup[len(filas)] = (f2['f2_frames'], p['screenerId'], p['screenerDefId'])
            if tiro:
                ex, mot = fase3(tiro, ev, p['defTeamId'])
                fila.update(tiro=tiro['id'], f3_exito=ex, f3_motivo=mot)
                ps = TR.get(tiro['startFrame'], {})
                if tiro['shooterId'] in ps:
                    # hoop: that of the half court where the shooter is (tracking)
                    aro = ((1 if ps[tiro['shooterId']][0] >= 0 else -1) * HOOP_X, 0.0)
                    off = {cp['playerId'] for cp in ev['chance_players']
                           if cp['chanceId'] == tiro['chanceId'] and cp['offense']}
                    dfn = {cp['playerId'] for cp in ev['chance_players']
                           if cp['chanceId'] == tiro['chanceId'] and not cp['offense']}
                    n_def = sum(dist(ps[i], aro) < RADIO_REBOTE for i in dfn if i in ps)
                    n_off = sum(dist(ps[i], aro) < RADIO_REBOTE for i in off
                                if i in ps and i != tiro['shooterId'])
                    fila['ventaja_rebote'] = n_def - n_off
            filas.append(fila)
        # Second read of the tracking: line crossing (Phase 1), recovery and roll (Phase 2)
        fr2 = set()
        for a, b, *_ in ventanas.values():
            fr2.update(range(a, b + 1))
        for (a, b), _, _ in recup.values():
            fr2.update(range(a, b + 1))
        for i in recup:
            fr2.update(filas[i]['_interiores'])
        for i, (S, _, fin2) in aprov.items():
            a0 = ventanas[i][0]
            fr2.update(range(a0, max(fin2, a0) + VENTANA_AYUDA + 1))
        TR2 = leer_tracking(trk, fr2)

        for i, (a, b, yS0, lado, H) in ventanas.items():
            f = filas[i]
            cruce = cruce_linea(TR2, a, b, yS0, lado, H)
            evs = f.pop('_ev1')
            acciones = [x for x in (f.pop('_bloq_pase'), f.pop('_bloq_drive')) if x is not None]
            f['cruza_linea'] = None if isinstance(cruce, float) else int(cruce is not None)
            if f['cruza_linea'] is None:
                f['t_bloq'] = None
            else:
                # Fails if he crosses the line and also drives from the screen or gives the direct pass to the screener
                falla = cruce is not None and bool(acciones)
                f['t_bloq'] = int(falla)
                if falla:
                    fe = max(cruce, min(acciones))
                    S, ayudas, fin2 = aprov[i]
                    motivos = {m for _, _, m in evs}
                    # It is exploited if the ball handler shoots, passes to the screener or forces a defender
                    # from outside the 2-on-2 to help (within 6 feet of the ball handler)
                    tira = 'cierre F1: rompen el bloqueo y tira el manejador' in motivos
                    pasa = f.get('pase_bloq') == 1
                    ayuda = hay_ayuda(TR2, H, ayudas, fe, max(fin2, fe) + VENTANA_AYUDA)
                    f['linea_estado'] = 'aprovechada' if (tira or ayuda) else 'sin_coste'
                    f['linea_ayuda'] = int(ayuda)
                    if f['linea_estado'] == 'aprovechada':
                        evs.append((fe, 'bloq', 'F1: el manejador gana la línea y ataca'))
                    else:
                        f['t_bloq'] = 0
            # Clean pass to the screener: exploited if the screener shoots, receives alone in the paint,
            # they triangulate or a defender from outside the 2-on-2 has to come out to him
            pl = [x for x in evs if x[2] == 'F1: pase limpio al bloqueador']
            if pl:
                S, ayudas, fin2 = aprov[i]
                motivos = {m for _, _, m in evs}
                directo = motivos & {'cierre F1: tiro en la continuación del bloqueador',
                                     'F1: el bloqueador recibe solo en la pintura',
                                     'cierre F1: triangulan con el bloqueador'}
                ayuda = hay_ayuda(TR2, S, ayudas, pl[0][0], pl[0][0] + VENTANA_AYUDA)
                f['pase_estado'] = 'aprovechado' if (directo or ayuda) else 'sin_coste'
                f['pase_ayuda'] = int(ayuda)
                if not (directo or ayuda):
                    evs = [x for x in evs if x[2] != 'F1: pase limpio al bloqueador']
            f['_ev1'] = evs
            for rol in ('bal', 'next', 'last', 'gk'):
                col = f't_{rol}'
                if rol == 'next' and f.get('sin_next'):
                    f[col] = None
                else:
                    f[col] = int(any(r == rol and not m.startswith('cierre') for _, r, m in evs))

        for i, ((a, b), S, SD) in recup.items():
            f = filas[i]
            evs = f.pop('_ev2')
            d_SD = {fi: dist(TR2[fi][S], TR2[fi][SD]) for fi in range(a, b + 1)
                    if fi in TR2 and S in TR2[fi] and SD in TR2[fi]}
            # Roll: before the screener's defender recovers the Last fails; afterwards, the screener's defender
            antes = despues = 0
            for fi in f.pop('_interiores'):
                if d_SD.get(fi, 99) <= RECUP_D:
                    evs.append((fi, 'bloq', 'F2: caída tras recuperar'))
                    despues = 1
                else:
                    evs.append((fi, 'last', 'F2: caída antes de que recupere el defensor del bloqueador'))
                    antes = 1
            f['caida_antes'], f['caida_despues'] = antes, despues
            # Recovery by degrees: on time (1.5 s after the pass out he is within 6 feet),
            # late without cost, or late and exploited. Only the last is an advantage for the offence.
            fr = a + RECUP_T
            llega = next((fi for fi in sorted(d_SD) if d_SD[fi] <= RECUP_D), None)
            f['recup_seg'] = None if llega is None else round((llega - a) / 25, 2)
            f['f2_seg'] = round((b - a) / 25, 2)
            f['recup_d_fin'] = round(d_SD[max(d_SD)], 1) if d_SD else None
            f['recup_d_ini'] = round(d_SD[min(d_SD)], 1) if d_SD else None
            if fr > b or fr not in d_SD:
                # Short Phase 2: measured at the decisive moment (outcome or end of Phase 2)
                decis = [fi for fi, _, m in evs if fi >= a and es_desenlace(m)]
                fd = min(decis) if decis else (max(d_SD) if d_SD else None)
                if fd is None:
                    f['recup_estado'] = 'sin_medida'
                elif decis and d_SD.get(fd, d_SD[max(d_SD)] if d_SD else 0) > RECUP_D:
                    f['recup_estado'] = 'corta_aprovechada'
                    evs.append((fd, 'bloq', 'F2: no recupera a tiempo'))
                else:
                    f['recup_estado'] = 'corta_neutra'
            elif d_SD[fr] <= RECUP_D:
                f['recup_estado'] = 'a_tiempo'
            else:
                recibe_solo = any(m == 'F2: el bloqueador recibe solo' for _, _, m in evs)
                # The touch or open shot arrives while the screener's defender is still far away
                gana_f2 = any(es_desenlace(m) and d_SD.get(fi, 99) > RECUP_D for fi, _, m in evs if fi >= a)
                if recibe_solo or antes or gana_f2:
                    f['recup_estado'] = 'tarde_aprovechada'
                    evs.append((fr, 'bloq', 'F2: no recupera a tiempo'))
                else:
                    f['recup_estado'] = 'tarde_sin_coste'
            f['t2_bloq_recup'] = int(any(r == 'bloq' and m in ('F2: no recupera a tiempo', 'F2: el bloqueador recibe solo')
                                         for _, r, m in evs))
            # Passes of the ball handler that end in a paint touch: blame goes to whoever let him get there in Phase 1
            for fr, desde_dentro in f.pop('_pases_H'):
                f_bloq, f_bal = f.get('t_bloq') == 1, f.get('t_bal') == 1
                if desde_dentro:
                    if f_bloq == f_bal:
                        f_bloq = f_bal = True
                    if f_bloq:
                        evs.append((fr, 'bloq', 'F2: el manejador asiste desde la pintura'))
                    if f_bal:
                        evs.append((fr, 'bal', 'F2: el manejador asiste desde la pintura'))
                elif f_bloq:
                    evs.append((fr, 'bloq', 'F2: ayuda provocada por el manejador'))
            f['_ev2'] = evs
            for rol in ('bloq', 'bal', 'next', 'last', 'gk', 'sin_rol'):
                col = f't2_{rol}'
                if (rol == 'next' and f.get('sin_next')) or (rol == 'sin_rol' and pd.isna(f.get('sin_rol'))):
                    f[col] = None
                else:
                    f[col] = int(any(r == rol for _, r, _ in evs))

        # First responsible: the first failure of the whole action (Phase 1 and Phase 2), only if the action ends in failure
        for f in filas[n_prev:]:
            if not f.get('roles_ok'):
                continue
            evs = sorted(f.pop('_ev1', []) + f.pop('_ev2', []))
            f['n_fallos'] = len(evs)
            f['n_ventajas'] = sum(not es_desenlace(m) for _, _, m in evs)
            # Complete sequence of offensive advantages (all, in order), even if the action does not end in failure
            f['secuencia'] = json.dumps([[int(fr), rol, m] for fr, rol, m in evs], ensure_ascii=False)
            fracaso = f.get('f1_exito') == 0 or f.get('f2_exito') == 0
            f['fracaso_accion'] = int(fracaso)
            if fracaso:
                if evs:
                    f['primer_frame'], f['primer_responsable'], f['primer_motivo'] = evs[0]
                else:
                    f['primer_responsable'] = 'ninguno'
        print(f'{g}: {len(shows)} shows', flush=True)

    df = pd.DataFrame(filas)
    df.to_csv(os.path.join(out_dir, 'shows_roles_fases.csv'), index=False)
    return df


if __name__ == '__main__':
    main(*sys.argv[1:4])
