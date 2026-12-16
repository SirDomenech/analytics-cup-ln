"""Red de ventajas del ataque en el bloqueo con show.

Cada punto es un tipo de ventaja que gana el ataque (un fallo de un rol), colocado en su fase.
Cada arista une una ventaja con la siguiente dentro de la misma acción. Las acciones empiezan
en el bloqueo y terminan en su desenlace (la defensa gana, o cómo pierde).

Uso:
    python red_ventajas.py <carpeta_eventos> <shows_roles_fases.csv> <salida.html>
"""
import collections
import json
import os
import sys

import numpy as np
import pandas as pd

import marco_pipeline as mp

ROL = {'bloq': 'Defensor del bloqueador', 'bal': 'Defensor del balón', 'next': 'Next',
       'last': 'Last', 'gk': 'Goalkeeper', 'sin_rol': 'Sin rol'}
TIPO = {
    'F1: pase limpio al bloqueador': 'Pase limpio al bloqueador',
    'F1: el bloqueador recibe solo en la pintura': 'Bloqueador solo en la pintura',
    'F1: rebasan al defensor del balón': 'Le rebasan en el 1c1',
    'F1: pase a la espalda': 'Pase a la espalda',
    'F1: pase directo a la esquina': 'Pase directo a la esquina',
    'F1: su atacante recibe y tira o le rebasa': 'Su atacante recibe y ataca',
    'F1: el manejador gana la línea y ataca': 'El manejador gana la línea',
    'cierre F1: rompen el bloqueo y tira el manejador': 'Tira el manejador',
    'cierre F1: tiro en la continuación del bloqueador': 'Tira el bloqueador',
    'cierre F1: tira el receptor del pase a la espalda': 'Tira el receptor (pase a la espalda)',
    'cierre F1: tira el receptor del pase hacia el lado de la jugada': 'Tira el receptor (pase al lado)',
    'cierre F1: triangulan con el bloqueador': 'Triangulan con el bloqueador',
    'cierre F1: pase a la esquina sin Next': 'Pase a la esquina',
    'F2: el bloqueador recibe solo': 'El bloqueador recibe solo',
    'F2: no recupera a tiempo': 'No recupera a tiempo',
    'F2: caída tras recuperar': 'Pase a la caída',
    'F2: caída antes de que recupere el defensor del bloqueador': 'Pase a la caída',
    'F2: pierde el 1c1 (su atacante toca la pintura)': 'Pierde el 1c1',
    'F2: pierde el 1c1 en la esquina': 'Pierde el 1c1 en la esquina',
    'F2: le rebasan en la esquina contraria': 'Le rebasan en la esquina contraria',
    'F2: ayuda provocada por el manejador': 'Ayuda provocada',
    'F2: el manejador asiste desde la pintura': 'El manejador asiste desde la pintura',
    'F2: tiro liberado de su atacante': 'Tiro liberado',
}
DES_F1 = {'finaliza en 2c2': 'Tiro dentro del 2c2', 'B: receptor tira': 'Tira el receptor del pase fuera',
          'B: receptor rebasa': 'El receptor rebasa', 'B: triangula con el bloqueador': 'Triangulación',
          'B: pase a la esquina del lado': 'Pase a la esquina'}
ORDEN_DES = ['La defensa gana', 'Tiro dentro del 2c2', 'Tira el receptor del pase fuera', 'Triangulación',
             'Pase a la esquina', 'El receptor rebasa', 'Toque de pintura', 'Tiro liberado']


def desenlace(r):
    if r.fracaso_accion != 1:
        return 'La defensa gana'
    if r.f2_exito == 0:
        return 'Toque de pintura' if r.f2_toque == 1 else 'Tiro liberado'
    return DES_F1.get(r.f1_motivo, r.f1_motivo)


def puntos_accion(ev_dir, d):
    """Primer tiro tras el bloqueo (antes de otro bloqueo) + tiros libres anotados de la posesión desde el bloqueo."""
    out = {}
    for g, dg in d.groupby('game'):
        ev = json.load(open(mp.buscar(ev_dir, f'{g}_dynamic_events*.json')))
        shots = {s['id']: s for s in ev['shots']}
        for _, r in dg.iterrows():
            p = 0.0
            if isinstance(r.tiro, str) and shots[r.tiro]['outcome']:
                p = 3.0 if shots[r.tiro]['three'] else 2.0
            p += sum(1 for x in ev['free_throws'] if x['possessionId'] == r.possession
                     and x['frame'] >= r.frame and x['outcome'])
            out[r.pick] = p
    return out


def main(ev_dir, csv, out, poa_csv=None):
    # PoA: puntos que añade cada tipo de ventaja (poa.py); clave (rol completo, motivo)
    poa = {}
    if poa_csv and os.path.exists(poa_csv):
        pc = pd.read_csv(poa_csv)
        poa = {(r.rol, r.ventaja): float(r.poa) for r in pc.itertuples()}
        poa_tipo = [dict(rol=r.rol, fase='Fase 2' if r.ventaja.startswith('F2') else 'Fase 1',
                         nombre=TIPO.get(r.ventaja, r.ventaja), n=int(r.n), poa=round(float(r.poa), 2),
                         lo=round(float(r.ic_lo), 2), hi=round(float(r.ic_hi), 2))
                    for r in pc.sort_values('poa', ascending=False).itertuples()]
    else:
        poa_tipo = []
    poa_nodo = collections.defaultdict(list)
    d = pd.read_csv(csv)
    d = d[d.roles_ok].copy()
    d['seq'] = d.secuencia.map(lambda s: [x for x in json.loads(s) if not mp.es_desenlace(x[2])])
    d['des'] = d.apply(desenlace, axis=1)
    # Puntos esperados de la acción (los mismos que usa el PoA: calidad del tiro × 2 o 3 + tiros libres anotados).
    # Si no están, puntos anotados.
    pa = os.path.join(os.path.dirname(poa_csv), 'poa_acciones.csv') if poa_csv else None
    if pa and os.path.exists(pa):
        d['puntos'] = d.pick.map(pd.read_csv(pa).set_index('pick').pts)
    else:
        d['puntos'] = d.pick.map(puntos_accion(ev_dir, d))
    d['n_ventajas'] = d.seq.map(len)  # solo ventajas intermedias, sin el desenlace

    # Nodos: (fase, rol, tipo). Posición horizontal: orden medio dentro de su fase.
    cuenta, pos_rel, puntos_nodo, fracaso_nodo = collections.Counter(), collections.defaultdict(list), \
        collections.defaultdict(list), collections.defaultdict(list)
    aristas = collections.Counter()
    for _, r in d.iterrows():
        cam = ['inicio']
        vistos = []
        for fr, rol, m in r.seq:
            fase = 'F2' if m.startswith('F2') else 'F1'
            nid = f'{fase}|{rol}|{TIPO.get(m, m)}'
            if (ROL.get(rol, rol), m) in poa:
                poa_nodo[nid].append(poa[(ROL.get(rol, rol), m)])
            if cam[-1] != nid:
                cam.append(nid)
                vistos.append((nid, fase))
        for fase in ('F1', 'F2'):
            de_fase = [n for n, f in vistos if f == fase]
            for i, n in enumerate(de_fase):
                pos_rel[n].append(i / max(1, len(de_fase) - 1) if len(de_fase) > 1 else 0.5)
        for n in set(cam[1:]):
            cuenta[n] += 1
            puntos_nodo[n].append(r.puntos)
            fracaso_nodo[n].append(r.fracaso_accion)
        fin = 'des|' + r.des
        cam.append(fin)
        cuenta[fin] += 1
        puntos_nodo[fin].append(r.puntos)
        for a, b in zip(cam, cam[1:]):
            aristas[(a, b)] += 1
    cuenta['inicio'] = len(d)
    puntos_nodo['inicio'] = list(d.puntos)
    fracaso_nodo['inicio'] = list(d.fracaso_accion)

    nodos = []
    for nid, n in cuenta.items():
        if nid == 'inicio':
            nodos.append(dict(id=nid, fase='inicio', rol=None, nombre='Bloqueo con show', n=n, rx=0.5))
        elif nid.startswith('des|'):
            nodos.append(dict(id=nid, fase='des', rol=None, nombre=nid[4:], n=n, rx=0.5,
                              orden=ORDEN_DES.index(nid[4:]) if nid[4:] in ORDEN_DES else 99))
        else:
            fase, rol, tipo = nid.split('|')
            nodos.append(dict(id=nid, fase=fase, rol=ROL.get(rol, rol), nombre=tipo, n=n,
                              rx=float(np.mean(pos_rel[nid])) if pos_rel[nid] else 0.5))
        nodos[-1]['puntos'] = round(float(np.mean(puntos_nodo[nid])), 2)
        if poa_nodo.get(nid):
            nodos[-1]['poa'] = round(float(np.mean(poa_nodo[nid])), 3)
            nodos[-1]['poa_total'] = round(float(np.sum(poa_nodo[nid])), 1)
        if fracaso_nodo.get(nid):
            nodos[-1]['fracaso'] = round(100 * float(np.mean(fracaso_nodo[nid])))
    enlaces = [dict(de=a, a=b, n=n) for (a, b), n in aristas.items()]

    # Puntos por número de ventajas
    d['nv'] = d.n_ventajas.clip(upper=3)
    barras = [dict(nv=('3 o más' if k == 3 else str(int(k))), n=int(len(g)), puntos=round(float(g.puntos.mean()), 2),
                   fracaso=round(100 * float(g.fracaso_accion.mean())))
              for k, g in d.groupby('nv')]

    # PoA concedido por rol, por cada 100 bloqueos
    poa_rol = collections.defaultdict(float)
    for x in nodos:
        if 'poa_total' in x:
            poa_rol[x['rol']] += x['poa_total']
    poa_rol = sorted(({'rol': k, 'v': round(100 * v / len(d), 1)} for k, v in poa_rol.items()), key=lambda z: -z['v'])
    datos = dict(nodos=nodos, poa_rol=poa_rol, poa_tipo=poa_tipo, enlaces=enlaces, barras=barras, n=len(d),
                 roles=[r for r in ROL.values() if any(x['rol'] == r for x in nodos)],
                 media_ventajas=round(float(d.n_ventajas.mean()), 2), media_puntos=round(float(d.puntos.mean()), 2),
                 kpi=dict(f1=round(100 * float(d.f1_exito.mean())), f2=round(100 * float(d.f2_exito.dropna().mean())),
                          n_f2=int(d.f2_exito.notna().sum()), fracaso=round(100 * float(d.fracaso_accion.mean())),
                          n_fracaso=int(d.fracaso_accion.sum()),
                          pendiente=round(float(np.polyfit(d.n_ventajas, d.puntos, 1)[0]), 2),
                          top=poa_tipo[0] if poa_tipo else None,
                          frecuente=max((x for x in poa_tipo if x['lo'] > 0), key=lambda x: x['n'], default=None)))
    with open(out, 'w', encoding='utf-8') as f:
        f.write(PLANTILLA.replace('/*DATOS*/null', json.dumps(datos, ensure_ascii=False)))
    print(f'{out}: {len(nodos)} nodos, {len(enlaces)} aristas, {len(d)} acciones')


PLANTILLA = r'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Red de ventajas: defensa del bloqueo con show</title>
<style>
.viz-root {
  color-scheme: light;
  --surface-1: #ffffff; --surface-2: #f6f6f6; --border: #e2e2e2; --grid: #ececec;
  --text-primary: #191919; --text-secondary: #666666; --node: #4a4a4a; --edge: #9a9a9a;
  --series-1: #257de0; --series-2: #f47230; --series-3: #00b894;
  --series-4: #f2a600; --series-5: #ee7fac; --series-6: #008a17; --seq: #257de0;
}
@media (prefers-color-scheme: dark) {
  :root:where(:not([data-theme="light"])) .viz-root {
    color-scheme: dark;
    --surface-1: #191919; --surface-2: #222222; --border: #333333; --grid: #2a2a2a;
    --text-primary: #efefef; --text-secondary: #9c9c9c; --node: #c4c4c4; --edge: #6a6a6a;
    --series-1: #338ced; --series-2: #e76624; --series-3: #00a888;
    --series-4: #d28e05; --series-5: #e24d8b; --series-6: #0aac23; --seq: #338ced;
  }
}
:root[data-theme="dark"] .viz-root {
  color-scheme: dark;
  --surface-1: #191919; --surface-2: #222222; --border: #333333; --grid: #2a2a2a;
  --text-primary: #efefef; --text-secondary: #9c9c9c; --node: #c4c4c4; --edge: #6a6a6a;
  --series-1: #338ced; --series-2: #e76624; --series-3: #00a888;
  --series-4: #d28e05; --series-5: #e24d8b; --series-6: #0aac23; --seq: #338ced;
}
html, body { margin: 0; }
body { font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
.viz-root { background: var(--surface-1); color: var(--text-primary); min-height: 100vh;
  padding: 28px 32px 40px; box-sizing: border-box; }
.eyebrow { font-size: 12px; letter-spacing: .06em; text-transform: uppercase; color: var(--text-secondary); margin: 0 0 4px; }
.kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 220px)); gap: 12px; margin: 14px 0 18px; }
.kpi { background: var(--surface-2); border-radius: 10px; padding: 10px 14px; }
.kpi .v { font-size: 26px; font-weight: 600; font-variant-numeric: tabular-nums; line-height: 1.1; }
.kpi .l { font-size: 12.5px; color: var(--text-secondary); margin-top: 4px; line-height: 1.35; }
.poa .raro { font-style: italic; }
h1 { font-size: 22px; font-weight: 600; margin: 0 0 6px; }
h2 { font-size: 16px; font-weight: 600; margin: 28px 0 4px; }
.sub { color: var(--text-secondary); font-size: 14px; margin: 0 0 14px; max-width: 960px; line-height: 1.45; }
.legend { display: flex; flex-wrap: wrap; gap: 6px 16px; font-size: 13px; margin: 0 0 8px; align-items: center; }
.legend button { all: unset; cursor: pointer; display: inline-flex; align-items: center; gap: 6px; padding: 3px 6px; border-radius: 6px; }
.legend button:hover, .legend button:focus-visible { background: var(--surface-2); outline: none; }
.legend button[aria-pressed="false"] { opacity: .35; }
.sw { width: 12px; height: 12px; border-radius: 50%; display: inline-block; }
.sw.neutro { background: var(--node); border-radius: 3px; }
svg { width: 100%; height: auto; display: block; overflow: visible; }
.banda { fill: var(--surface-2); }
.banda-t { font-size: 12px; font-weight: 600; fill: var(--text-secondary); text-transform: uppercase; letter-spacing: .05em; }
.edge { fill: none; stroke: var(--edge); stroke-opacity: .28; stroke-linecap: round; transition: stroke-opacity .12s; }
.sep { stroke: var(--edge); stroke-dasharray: 3 4; }
.edge.dim { stroke-opacity: .04; } .edge.hot { stroke-opacity: .85; }
.nd { stroke: var(--surface-1); stroke-width: 2px; cursor: pointer; transition: opacity .12s; }
.nd.dim { opacity: .18; }
.lbl { font-size: 12px; fill: var(--text-primary); paint-order: stroke; stroke: var(--surface-1); stroke-width: 4px; stroke-linejoin: round; pointer-events: none; }
.lbl.dim { opacity: .15; }
.lbl .n { fill: var(--text-secondary); }
#tip { position: fixed; pointer-events: none; background: var(--surface-1); color: var(--text-primary);
  border: 1px solid var(--border); border-radius: 8px; padding: 8px 10px; font-size: 13px;
  box-shadow: 0 4px 14px rgba(0,0,0,.12); display: none; max-width: 340px; line-height: 1.45; z-index: 2; }
#tip .m { color: var(--text-secondary); }
.bars { display: grid; grid-template-columns: 90px 1fr 150px; gap: 8px 12px; align-items: center; max-width: 760px; font-size: 13px; margin-top: 10px; }
#barsPoa { grid-template-columns: 170px 1fr 170px; }
.bar-bg { position: relative; height: 22px; }
.bar { position: absolute; left: 0; top: 3px; height: 16px; background: var(--seq); border-radius: 0 4px 4px 0; }
.media { position: absolute; top: -4px; bottom: -4px; border-left: 2px dashed var(--text-secondary); }
.media-t { position: absolute; top: 0; transform: translateX(-50%); font-size: 12px; color: var(--text-secondary); white-space: nowrap; }
.poa { width: 100%; max-width: 900px; display: block; margin-top: 8px; }
.poa .rej { stroke: var(--edge); stroke-opacity: .4; } .poa .cero { stroke: var(--text-secondary); stroke-width: 1.5; }
.poa .ic { stroke: var(--text-secondary); stroke-width: 1.5; } .poa .eje { font-size: 11px; fill: var(--text-secondary); }
.lbl2 { font-size: 12.5px; fill: var(--text-primary); } .lbl2 .m, .poa .m { fill: var(--text-secondary); }
.seg { display: flex; gap: 6px; align-items: center; font-size: 13px; margin: 4px 0 6px; }
.seg button { all: unset; cursor: pointer; padding: 3px 10px; border-radius: 6px; border: 1px solid var(--edge); }
.seg button[aria-pressed="true"] { background: var(--surface-2); border-color: var(--text-secondary); }
.bars .v { font-variant-numeric: tabular-nums; color: var(--text-secondary); }
.bars .k { font-variant-numeric: tabular-nums; }
.bars .row { display: contents; }
.bars .row:hover .bar { filter: brightness(1.1); }
details { margin-top: 22px; font-size: 13px; }
summary { cursor: pointer; color: var(--text-secondary); }
table { border-collapse: collapse; margin-top: 10px; }
th, td { text-align: left; padding: 4px 12px 4px 0; border-bottom: 1px solid var(--border); }
td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
.nota { color: var(--text-secondary); font-size: 12px; margin-top: 16px; max-width: 960px; line-height: 1.45; }
</style>
</head>
<body>
<div class="viz-root">
  <p class="eyebrow">Bloqueo directo con show · red de ventajas y PoA</p>
  <h1>El show se pierde por el pase al bloqueador, y cada ventaja que se encadena se paga</h1>
  <div class="kpis" id="kpis"></div>
  <p class="sub" id="sub"></p>
  <div class="legend" id="legend" role="group" aria-label="Filtrar por rol"></div>
  <div class="seg" id="tam" role="group" aria-label="Tamaño de los puntos"><span class="m">Tamaño de los puntos:</span>
    <button aria-pressed="true" data-k="n">Veces que ocurre</button><button aria-pressed="false" data-k="poa">PoA (puntos que vale cada vez)</button></div>
  <svg id="red" role="img" aria-label="Red de ventajas del ataque por fases"></svg>

  <h2>Puntos esperados según las ventajas que encadena el ataque</h2>
  <p class="sub" style="margin-bottom:0">Puntos esperados por acción (calidad del tiro × 2 o 3, más tiros libres anotados) según el número de ventajas que gana el ataque. <span id="pend"></span></p>
  <div class="bars" id="bars"></div>

  <h2>PoA: cuántos puntos vale cada ventaja</h2>
  <p class="sub" style="margin-bottom:0">PoA (points of attack): los puntos que añade a la acción cada ventaja concreta, frente a la misma acción sin ella. Se estima con una regresión sobre todas las ventajas a la vez (ridge, validada dejando un partido fuera). La línea fina es el intervalo del 95 % por remuestreo de partidos; si cruza el cero, el efecto no está claro. En cursiva, ventajas con menos de 15 casos. Los puntos son esperados (calidad del tiro de SkillCorner), no anotados, para quitar el azar de meter o fallar.</p>
  <div id="poaTipo"></div>

  <details>
    <summary>Ver los datos en tabla</summary>
    <table id="tabla"><thead><tr><th>Fase</th><th>Rol que falla</th><th>Ventaja del ataque</th><th class="num">Acciones</th><th class="num">Acaban en fracaso</th><th class="num">Puntos esperados por acción</th><th class="num">PoA por vez</th><th class="num">PoA total</th></tr></thead><tbody></tbody></table>
  </details>
  <p class="nota">Bloqueos directos con show, 10 partidos de la ACB 2025-26 (datos abiertos de SkillCorner). Cada punto es un tipo de ventaja que gana el ataque: el fallo de un rol defensivo según las reglas de marco_teorico.md (sección 9, versión 2). Solo cuentan las ventajas que el ataque aprovecha; el tiro, el toque de pintura y el tiro liberado son el desenlace, no una ventaja. Un tiro bien defendido en el 2c2 (nivel de contestación plus o blocked de SkillCorner) cuenta como victoria de la defensa. Su tamaño es el número de acciones en las que aparece y su color, el rol que falla. Dentro de cada fase, los puntos más a la izquierda suelen llegar antes. Las aristas unen cada ventaja con la siguiente de la misma acción; su grosor es el número de acciones. Puntos esperados por acción: calidad del primer tiro después del bloqueo (shotQuality de SkillCorner) × 2 o 3, más los tiros libres anotados de la posesión; son los mismos que usa el PoA.</p>
  <div id="tip" role="tooltip"></div>
</div>
<script>
const D = /*DATOS*/null;
const COLOR = {'Defensor del bloqueador':'--series-1','Defensor del balón':'--series-2','Next':'--series-3',
  'Last':'--series-4','Goalkeeper':'--series-5','Sin rol':'--series-6'};
const activos = new Set(D.roles);
document.getElementById('sub').textContent =
  `${D.n} bloqueos con show. Cada acción empieza en el bloqueo, recorre las ventajas que gana el ataque (de media, ${String(D.media_ventajas).replace('.', ',')} por acción) y acaba en su desenlace. Pasa el ratón por un punto para ver de dónde vienen y adónde van sus acciones; pulsa un rol para aislarlo.`;

const lg = document.getElementById('legend');
D.roles.forEach(r => { const b = document.createElement('button'); b.setAttribute('aria-pressed', 'true');
  b.innerHTML = `<span class="sw" style="background:var(${COLOR[r]})"></span>${r}`;
  b.onclick = () => { activos.has(r) ? activos.delete(r) : activos.add(r);
    if (!activos.size) D.roles.forEach(x => activos.add(x));
    [...lg.querySelectorAll('button')].forEach((x, i) => x.setAttribute('aria-pressed', activos.has(D.roles[i]))); aplicarFiltro(); };
  lg.appendChild(b); });
const neutro = document.createElement('span'); neutro.style.cssText = 'display:inline-flex;align-items:center;gap:6px;color:var(--text-secondary)';
neutro.innerHTML = '<span class="sw neutro"></span>Bloqueo y desenlaces'; lg.appendChild(neutro);

const tip = document.getElementById('tip');
const mostrar = (e, h) => { tip.innerHTML = h; tip.style.display = 'block';
  tip.style.left = Math.min(e.clientX + 14, innerWidth - tip.offsetWidth - 8) + 'px'; tip.style.top = (e.clientY + 14) + 'px'; };
const ocultar = () => tip.style.display = 'none';
const fmt = x => String(x).replace('.', ',');

// ---------- Disposición ----------
const W = 1280, H = 780, TOP = 56, ETQ = 5;
const BANDAS = {inicio: [40, 40], F1: [230, 520], F2: [640, 900], des: [1040, 1040]};
const ROLORD = Object.fromEntries(D.roles.map((r, i) => [r, i]));
const nmax = Math.max(...D.nodos.filter(n => n.fase === 'F1' || n.fase === 'F2').map(n => n.n));
const R = n => n.fase === 'inicio' ? 18 : n.fase === 'des' ? 5 + 13 * Math.sqrt(n.n / D.n) * 1.6 : 4 + 20 * Math.sqrt(n.n / nmax);
D.nodos.forEach(n => { const [a, b] = BANDAS[n.fase]; n.x = a + (b - a) * n.rx; n.r = R(n); });
// Nombres repetidos en varios roles: se añade el rol a la etiqueta
const CORTO = {'Defensor del bloqueador':'def. bloqueador','Defensor del balón':'def. balón','Next':'Next','Last':'Last','Goalkeeper':'Goalkeeper','Sin rol':'sin rol'};
const rep = {}; D.nodos.forEach(n => { if (n.rol) rep[n.nombre] = (rep[n.nombre] || 0) + 1; });
D.nodos.forEach(n => { n.etq = n.rol && rep[n.nombre] > 1 ? `${n.nombre} · ${CORTO[n.rol]}` : n.nombre; });
// y: por rol dentro de cada fase; se separan los puntos y las etiquetas que chocan
const ancho = n => n.n >= ETQ ? n.r + 6 + 6.6 * (n.etq.length + String(n.n).length + 1) : n.r;
['F1', 'F2'].forEach(f => {
  const ns = D.nodos.filter(n => n.fase === f).sort((a, b) => ROLORD[a.rol] - ROLORD[b.rol] || b.n - a.n);
  ns.forEach((n, i) => { n.y = TOP + 20 + (H - TOP - 60) * (i + .5) / ns.length; });
  for (let it = 0; it < 400; it++) {
    ns.forEach(a => ns.forEach(b => { if (a === b) return;
      const solapX = (a.x - a.r < b.x + ancho(b)) && (b.x - b.r < a.x + ancho(a));
      const dy = b.y - a.y, min = solapX ? Math.max(a.r, 8) + Math.max(b.r, 8) + 10 : a.r + b.r + 26;
      const dist = solapX ? Math.abs(dy) : Math.hypot(b.x - a.x, dy);
      if (dist < min) { const m = (min - dist) / 2 * (dy >= 0 ? 1 : -1); a.y -= m * .5; b.y += m * .5; } }));
    ns.forEach(n => { n.y = Math.max(TOP + n.r + 8, Math.min(H - n.r - 10, n.y)); });
  }
});
const des = D.nodos.filter(n => n.fase === 'des').sort((a, b) => a.orden - b.orden);
// La defensa gana arriba, separada; debajo, los desenlaces en los que pierde
const pierde = des.filter(n => n.nombre !== 'La defensa gana');
des.forEach(n => { if (n.nombre === 'La defensa gana') n.y = TOP + 40; });
pierde.forEach((n, i) => n.y = TOP + 150 + (H - TOP - 190) * i / Math.max(1, pierde.length - 1));
D.nodos.filter(n => n.fase === 'inicio').forEach(n => n.y = TOP + (H - TOP) / 2);
const byId = Object.fromEntries(D.nodos.map(n => [n.id, n]));

// ---------- Dibujo ----------
const svg = document.getElementById('red'); svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
const NS = 'http://www.w3.org/2000/svg';
const el = (t, a, p = svg) => { const e = document.createElementNS(NS, t); Object.entries(a).forEach(([k, v]) => e.setAttribute(k, v)); p.appendChild(e); return e; };
[['F1', 'Fase 1 · 2c2'], ['F2', 'Fase 2 · balón fuera']].forEach(([f, t]) => {
  const [a, b] = BANDAS[f]; el('rect', {x: a - 40, y: TOP - 8, width: b - a + 80, height: H - TOP + 4, rx: 12, class: 'banda'});
  el('text', {x: a - 40, y: TOP - 18, class: 'banda-t'}).textContent = t; });
el('text', {x: 10, y: TOP - 18, class: 'banda-t'}).textContent = 'Inicio';
el('text', {x: BANDAS.des[0] - 10, y: TOP - 18, class: 'banda-t'}).textContent = 'Desenlace';
el('text', {x: BANDAS.des[0] - 10, y: TOP + 118, class: 'banda-t'}).textContent = 'La defensa pierde';
el('line', {x1: BANDAS.des[0] - 10, x2: W - 10, y1: TOP + 100, y2: TOP + 100, class: 'sep'});

const gE = el('g', {}), gN = el('g', {}), gL = el('g', {});
// Escala del grosor sin la arista directa bloqueo → desenlace (las acciones sin ventajas), que la aplastaría
const directa = e => byId[e.de].fase === 'inicio' && byId[e.a].fase === 'des';
const wmax = Math.max(...D.enlaces.filter(e => !directa(e)).map(e => e.n));
const aristas = D.enlaces.map(e => {
  const s = byId[e.de], t = byId[e.a];
  let d;
  if (s.fase === t.fase) {   // misma fase: arco
    const mx = (s.x + t.x) / 2, my = Math.min(s.y, t.y) - 30 - Math.abs(s.y - t.y) * .15;
    d = `M${s.x},${s.y} Q${mx + (t.y - s.y) * .25},${my} ${t.x},${t.y}`;
  } else { const c = (t.x - s.x) * .45; d = `M${s.x},${s.y} C${s.x + c},${s.y} ${t.x - c},${t.y} ${t.x},${t.y}`; }
  const col = s.rol ? `var(${COLOR[s.rol]})` : (t.rol ? `var(${COLOR[t.rol]})` : 'var(--edge)');
  // Las aristas llevan el color del rol que concede la ventaja de origen; las del bloqueo, gris
  const p = el('path', {d, class: 'edge', 'stroke-width': 1 + 11 * Math.sqrt(Math.min(1, e.n / wmax)),
    style: s.rol ? `stroke:${col}` : ''}, gE);
  p.addEventListener('mousemove', ev => { foco(new Set([s.id, t.id]), new Set([p]), col);
    mostrar(ev, `<b>${e.n} acciones</b><br><span class="m">${s.nombre}${s.rol ? ' (' + s.rol + ')' : ''}</span><br>→ ${t.nombre}${t.rol ? ' <span class="m">(' + t.rol + ')</span>' : ''}`); });
  p.addEventListener('mouseleave', () => { foco(null); ocultar(); });
  return {e, s, t, p, col, base: s.rol ? col : ''};
});

const nodosSvg = D.nodos.map(n => {
  const fill = n.rol ? `var(${COLOR[n.rol]})` : 'var(--node)';
  const c = n.fase === 'des' || n.fase === 'inicio'
    ? el('rect', {x: n.x - 7, y: n.y - n.r, width: 14, height: 2 * n.r, rx: 4, class: 'nd', style: `fill:${fill}`}, gN)
    : el('circle', {cx: n.x, cy: n.y, r: n.r, class: 'nd', style: `fill:${fill}`}, gN);
  const etiqueta = n.fase === 'des' || n.fase === 'inicio' || n.n >= ETQ;
  let t = null;
  if (etiqueta) {
    const izq = n.fase === 'inicio';
    t = el('text', {x: n.fase === 'des' ? n.x + 14 : izq ? n.x - 4 : n.x + n.r + 6, y: izq ? n.y + n.r + 18 : n.y + 4,
      'text-anchor': 'start', class: 'lbl'}, gL);
    t.textContent = n.etq + ' '; const s = el('tspan', {class: 'n'}, t); s.textContent = n.n;
  }
  const h = ev => { const vec = new Set([n.id]), ps = new Set();
    aristas.forEach(a => { if (a.s.id === n.id || a.t.id === n.id) { vec.add(a.s.id); vec.add(a.t.id); ps.add(a.p); } });
    foco(vec, ps, null);
    const fr = n.fracaso !== undefined && n.fase !== 'des' ? `<br>Acaban en fracaso: ${n.fracaso} %` : '';
    mostrar(ev, `<b>${n.etq}</b>${n.rol ? '<br><span class="m">' + n.rol + ' · ' + (n.fase === 'F1' ? 'Fase 1' : 'Fase 2') + '</span>' : ''}<br>${n.n} acciones${fr}<br>Puntos esperados por acción: ${fmt(n.puntos)}${n.poa !== undefined ? `<br><b>PoA: ${fmt((n.poa >= 0 ? '+' : '') + n.poa.toFixed(2))} pts cada vez</b> · ${fmt(n.poa_total.toFixed(1))} en total` : ''}`); };
  c.addEventListener('mousemove', h); c.addEventListener('mouseleave', () => { foco(null); ocultar(); });
  return {n, c, t};
});

function foco(vec, ps, col) {
  aristas.forEach(a => { const on = ps && ps.has(a.p);
    a.p.classList.toggle('dim', !!ps && !on); a.p.classList.toggle('hot', !!on);
    a.p.style.stroke = on ? (col || a.col) : a.base; });
  nodosSvg.forEach(({n, c, t}) => { const off = vec && !vec.has(n.id); c.classList.toggle('dim', off); if (t) t.classList.toggle('dim', off); });
  if (!vec) aplicarFiltro();
}
function aplicarFiltro() {
  const todos = activos.size === D.roles.length;
  nodosSvg.forEach(({n, c, t}) => { const off = !todos && n.rol && !activos.has(n.rol); c.classList.toggle('dim', off); if (t) t.classList.toggle('dim', off); });
  aristas.forEach(a => { const on = !todos && ((a.s.rol && activos.has(a.s.rol)) || (a.t.rol && activos.has(a.t.rol)));
    a.p.classList.toggle('dim', !todos && !on); a.p.classList.toggle('hot', on); a.p.style.stroke = on ? a.col : a.base; });
}

// ---------- Barras: puntos por número de ventajas ----------
const bx = document.getElementById('bars'); const pmax = Math.max(...D.barras.map(b => b.puntos));
D.barras.forEach(b => { const row = document.createElement('div'); row.className = 'row';
  row.innerHTML = `<div class="k">${b.nv} ${b.nv === '1' ? 'ventaja' : 'ventajas'}</div>
    <div class="bar-bg"><div class="bar" style="width:${100 * b.puntos / pmax}%"></div><div class="media" style="left:${100 * D.media_puntos / pmax}%"></div></div>
    <div class="v">${fmt(b.puntos.toFixed(2))} pts · ${b.n} acciones</div>`;
  row.addEventListener('mousemove', e => mostrar(e, `<b>${b.nv} ${b.nv === '1' ? 'ventaja' : 'ventajas'}</b><br>${b.n} acciones<br>Puntos esperados por acción: ${fmt(b.puntos.toFixed(2))}<br>Acaban en fracaso: ${b.fracaso} %`));
  row.addEventListener('mouseleave', ocultar); bx.appendChild(row); });
{ const row = document.createElement('div'); row.className = 'row';
  row.innerHTML = `<div></div><div class="bar-bg" style="height:16px"><span class="media-t" style="left:${100 * D.media_puntos / pmax}%">media ${fmt(D.media_puntos.toFixed(2))} pts</span></div><div></div>`;
  bx.appendChild(row); }

// ---------- Tabla ----------
const tb = document.querySelector('#tabla tbody');
D.nodos.filter(n => n.rol).sort((a, b) => a.fase.localeCompare(b.fase) || b.n - a.n).forEach(n => {
  const tr = document.createElement('tr');
  tr.innerHTML = `<td>${n.fase === 'F1' ? 'Fase 1' : 'Fase 2'}</td><td>${n.rol}</td><td>${n.nombre}</td><td class="num">${n.n}</td><td class="num">${n.fracaso} %</td><td class="num">${fmt(n.puntos.toFixed(2))}</td><td class="num">${n.poa !== undefined ? fmt((n.poa >= 0 ? '+' : '') + n.poa.toFixed(2)) : '—'}</td><td class="num">${n.poa_total !== undefined ? fmt(n.poa_total.toFixed(1)) : '—'}</td>`;
  tb.appendChild(tr); });
// ---------- Cifras clave ----------
{ const K = D.kpi, f = x => fmt((x >= 0 ? '+' : '') + x.toFixed(2));
  const tiles = [[`${K.f1} %`, 'de los bloqueos: la defensa gana el 2c2 (Fase 1)'],
    [`${K.f2} %`, `de los ${K.n_f2} con balón fuera: la defensa niega pintura y tiro liberado (Fase 2)`],
    [`${K.fracaso} %`, `de las acciones (${K.n_fracaso}) acaban con ventaja clara del ataque`]];
  if (K.frecuente) tiles.push([`${f(K.frecuente.poa)} pts`, `vale cada ${K.frecuente.nombre.toLowerCase()} (${K.frecuente.n} veces): el error caro más frecuente`]);
  document.getElementById('kpis').innerHTML = tiles.map(([v, l]) => `<div class="kpi"><div class="v">${v}</div><div class="l">${l}</div></div>`).join('');
  document.getElementById('pend').textContent = `Cada ventaja más suma unos ${fmt(K.pendiente.toFixed(2))} puntos.`; }

// ---------- PoA por ventaja concreta (barras divergentes desde 0, con intervalo) ----------
{ const cont = document.getElementById('poaTipo');
  const LW = 380, VW = 120, PW = 420, FH = 24, top = 22;
  const lo = Math.min(-0.2, ...D.poa_tipo.map(b => b.lo)), hi = Math.max(0.2, ...D.poa_tipo.map(b => b.hi));
  const X = v => LW + PW * (v - lo) / (hi - lo);
  const g = document.createElementNS(NS, 'svg'); const Ht = top + FH * D.poa_tipo.length + 8;
  g.setAttribute('viewBox', `0 0 ${LW + PW + VW + 20} ${Ht}`); g.setAttribute('class', 'poa'); g.setAttribute('role', 'img');
  g.setAttribute('aria-label', 'PoA de cada ventaja con su intervalo'); cont.appendChild(g);
  for (let t = Math.ceil(lo * 4) / 4; t <= hi + 1e-9; t += .25) {
    el('line', {x1: X(t), x2: X(t), y1: top - 6, y2: Ht - 6, class: Math.abs(t) < 1e-9 ? 'cero' : 'rej'}, g);
    el('text', {x: X(t), y: top - 10, class: 'eje', 'text-anchor': 'middle'}, g).textContent = fmt((t > 0 ? '+' : '') + t.toFixed(2)); }
  D.poa_tipo.forEach((b, i) => { const y = top + FH * i + FH / 2; const col = `var(${COLOR[b.rol]})`;
    const lab = el('text', {x: LW - 10, y: y + 4, 'text-anchor': 'end', class: 'lbl2' + (b.n < 15 ? ' raro' : '')}, g);
    lab.textContent = b.nombre + ' '; const sp = el('tspan', {class: 'm'}, lab); sp.textContent = `· ${CORTO[b.rol]} · ${b.fase}`;
    el('line', {x1: X(b.lo), x2: X(b.hi), y1: y, y2: y, class: 'ic'}, g);
    const x0 = X(0), x1 = X(b.poa);
    el('rect', {x: Math.min(x0, x1), y: y - 6, width: Math.max(2, Math.abs(x1 - x0)), height: 12, rx: 3, style: `fill:${col}`}, g);
    el('text', {x: LW + PW + 12, y: y + 4, class: 'lbl2'}, g).textContent = `${fmt((b.poa >= 0 ? '+' : '') + b.poa.toFixed(2))} pts · ${b.n} veces${b.n < 15 ? ' (pocos casos)' : ''}`;
    const hit = el('rect', {x: 0, y: y - FH / 2, width: LW + PW + VW, height: FH, fill: 'transparent'}, g);
    hit.addEventListener('mousemove', e => mostrar(e, `<b>${b.nombre}</b><br><span class="m">${b.rol} · ${b.fase}</span><br>${b.n} veces<br><b>PoA: ${fmt((b.poa >= 0 ? '+' : '') + b.poa.toFixed(2))} pts</b><br>IC 95 %: ${fmt(b.lo.toFixed(2))} a ${fmt(b.hi.toFixed(2))}`));
    hit.addEventListener('mouseleave', ocultar); }); }

// ---------- Tamaño: frecuencia o PoA total ----------
const pmaxT = Math.max(...D.nodos.filter(n => n.poa !== undefined).map(n => n.poa), 1e-9);
document.querySelectorAll('#tam button').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('#tam button').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
  const k = b.dataset.k;
  nodosSvg.forEach(({n, c, t}) => { if (!n.rol) return;
    const r = k === 'n' ? n.r : 3 + 21 * Math.sqrt(Math.max(0, n.poa || 0) / pmaxT);
    c.setAttribute('r', r);
    if (t) { t.setAttribute('x', n.x + r + 6); t.lastChild.textContent = k === 'n' ? n.n : fmt(((n.poa || 0) >= 0 ? '+' : '') + (n.poa || 0).toFixed(2)) + ' pts'; } });
}));
aplicarFiltro();
</script>
</body>
</html>
'''

if __name__ == '__main__':
    main(*sys.argv[1:5])
