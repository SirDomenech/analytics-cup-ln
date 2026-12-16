"""Diagrama de flujo (Sankey) de las ventajas del ataque en el bloqueo con show.

Columnas: rol que falla primero → cómo falla → cómo pierde la defensa.
Solo acciones que acaban en fracaso defensivo (Fase 1 o Fase 2).

Uso:
    python diagrama_flujo.py <shows_roles_fases.csv> <salida.html>
"""
import json
import sys

import pandas as pd

ROLES = {'bloq': 'Defensor del bloqueador', 'bal': 'Defensor del balón', 'next': 'Next',
         'last': 'Last', 'gk': 'Goalkeeper', 'sin_rol': 'Sin rol', 'ninguno': 'Sin responsable'}

COMO = {  # motivo del primer fallo → grupo
    'F1: pase limpio al bloqueador': 'Pase limpio al bloqueador',
    'F1: el bloqueador recibe solo en la pintura': 'Continuación del bloqueador',
    'cierre F1: tiro en la continuación del bloqueador': 'Continuación del bloqueador',
    'cierre F1: triangulan con el bloqueador': 'Continuación del bloqueador',
    'F1: el manejador gana la línea y ataca': 'Rompen el bloqueo',
    'cierre F1: rompen el bloqueo y tira el manejador': 'Rompen el bloqueo',
    'F1: rebasan al defensor del balón': 'Rompen el bloqueo',
    'F1: pase directo a la esquina': 'Pase fuera sin tapar',
    'F1: su atacante recibe y tira o le rebasa': 'Pase fuera sin tapar',
    'F1: pase a la espalda': 'Pase fuera sin tapar',
    'cierre F1: tira el receptor del pase a la espalda': 'Pase fuera sin tapar',
    'cierre F1: tira el receptor del pase hacia el lado de la jugada': 'Pase fuera sin tapar',
    'cierre F1: pase a la esquina sin Next': 'Pase fuera sin tapar',
    'F2: no recupera a tiempo': 'No recupera (F2)',
    'F2: el bloqueador recibe solo': 'No recupera (F2)',
    'F2: caída tras recuperar': 'No recupera (F2)',
    'F2: caída antes de que recupere el defensor del bloqueador': 'No recupera (F2)',
    'F2: pierde el 1c1 (su atacante toca la pintura)': 'Pierde el 1c1 (F2)',
    'F2: pierde el 1c1 en la esquina': 'Pierde el 1c1 (F2)',
    'F2: le rebasan en la esquina contraria': 'Pierde el 1c1 (F2)',
    'F2: ayuda provocada por el manejador': 'Ayuda provocada (F2)',
    'F2: el manejador asiste desde la pintura': 'Ayuda provocada (F2)',
    'F2: tiro liberado de su atacante': 'Tiro liberado (F2)',
}
ORDEN_COMO = ['Rompen el bloqueo', 'Pase limpio al bloqueador', 'Continuación del bloqueador',
              'Pase fuera sin tapar', 'No recupera (F2)', 'Ayuda provocada (F2)', 'Pierde el 1c1 (F2)',
              'Tiro liberado (F2)', 'Sin fallo previo']

DESENLACE_F1 = {'finaliza en 2c2': 'Tiro dentro del 2c2', 'B: receptor tira': 'Tira el receptor del pase fuera',
                'B: receptor rebasa': 'El receptor rebasa', 'B: triangula con el bloqueador': 'Triangulación',
                'B: pase a la esquina del lado': 'Pase a la esquina'}
ORDEN_DES = ['Tiro dentro del 2c2', 'Tira el receptor del pase fuera', 'El receptor rebasa', 'Triangulación',
             'Pase a la esquina', 'Toque de pintura (F2)', 'Tiro liberado (F2)']


def desenlace(r):
    if r.f2_exito == 0:
        return 'Toque de pintura (F2)' if r.f2_toque == 1 else 'Tiro liberado (F2)'
    return DESENLACE_F1.get(r.f1_motivo, r.f1_motivo)


def main(csv, out):
    d = pd.read_csv(csv)
    d = d[d.roles_ok & (d.fracaso_accion == 1)].copy()
    d['origen'] = d.primer_responsable.map(ROLES)
    d['como'] = d.primer_motivo.map(COMO).fillna('Sin fallo previo')
    d['des'] = d.apply(desenlace, axis=1)
    n_total = int(pd.read_csv(csv).roles_ok.sum())

    orden_origen = list(d.origen.value_counts().index)
    if 'Sin responsable' in orden_origen:
        orden_origen.remove('Sin responsable')
        orden_origen.append('Sin responsable')
    nodos = ([dict(id='o:' + x, nombre=x, col=0) for x in orden_origen]
             + [dict(id='c:' + x, nombre=x, col=1) for x in ORDEN_COMO if (d.como == x).any()]
             + [dict(id='d:' + x, nombre=x, col=2) for x in ORDEN_DES if (d.des == x).any()])
    enlaces = []
    for (o, c), n in d.groupby(['origen', 'como']).size().items():
        enlaces.append(dict(de='o:' + o, a='c:' + c, n=int(n), origen=o))
    for (o, c, x), n in d.groupby(['origen', 'como', 'des']).size().items():
        enlaces.append(dict(de='c:' + c, a='d:' + x, n=int(n), origen=o))
    tabla = (d.groupby(['origen', 'como', 'des']).size().reset_index(name='n')
             .sort_values('n', ascending=False).to_dict('records'))
    datos = dict(nodos=nodos, enlaces=enlaces, tabla=tabla, n_fracasos=len(d), n_total=n_total,
                 roles=orden_origen)
    html = PLANTILLA.replace('/*DATOS*/null', json.dumps(datos, ensure_ascii=False))
    with open(out, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'{out}: {len(d)} fracasos de {n_total} acciones')


PLANTILLA = r'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>De dónde vienen las ventajas: defensa del bloqueo con show</title>
<style>
.viz-root {
  color-scheme: light;
  --surface-1: #ffffff; --surface-2: #f6f6f6; --border: #e2e2e2;
  --text-primary: #191919; --text-secondary: #666666; --node: #4a4a4a;
  --series-1: #257de0; --series-2: #f47230; --series-3: #00b894;
  --series-4: #f2a600; --series-5: #ee7fac; --series-6: #008a17; --series-none: #b5b5b5;
}
@media (prefers-color-scheme: dark) {
  :root:where(:not([data-theme="light"])) .viz-root {
    color-scheme: dark;
    --surface-1: #191919; --surface-2: #222222; --border: #333333;
    --text-primary: #efefef; --text-secondary: #9c9c9c; --node: #c4c4c4;
    --series-1: #338ced; --series-2: #e76624; --series-3: #00a888;
    --series-4: #d28e05; --series-5: #e24d8b; --series-6: #0aac23; --series-none: #5a5a5a;
  }
}
:root[data-theme="dark"] .viz-root {
  color-scheme: dark;
  --surface-1: #191919; --surface-2: #222222; --border: #333333;
  --text-primary: #efefef; --text-secondary: #9c9c9c; --node: #c4c4c4;
  --series-1: #338ced; --series-2: #e76624; --series-3: #00a888;
  --series-4: #d28e05; --series-5: #e24d8b; --series-6: #0aac23; --series-none: #5a5a5a;
}
html, body { margin: 0; }
body { font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
.viz-root { background: var(--surface-1); color: var(--text-primary); min-height: 100vh;
  padding: 28px 32px 40px; box-sizing: border-box; }
h1 { font-size: 22px; font-weight: 600; margin: 0 0 6px; }
.nota-color { color: var(--text-secondary); font-size: 13px; margin: -4px 0 12px; }
.sub { color: var(--text-secondary); font-size: 14px; margin: 0 0 18px; max-width: 900px; line-height: 1.45; }
.cols { display: grid; grid-template-columns: 1fr 1fr 1fr; font-size: 12px; font-weight: 600;
  color: var(--text-secondary); text-transform: uppercase; letter-spacing: .04em; margin: 0 0 6px; }
.cols div:nth-child(2) { text-align: center; } .cols div:nth-child(3) { text-align: right; }
.legend { display: flex; flex-wrap: wrap; gap: 6px 16px; font-size: 13px; margin: 0 0 14px; }
.legend button { all: unset; cursor: pointer; display: inline-flex; align-items: center; gap: 6px;
  padding: 3px 6px; border-radius: 6px; }
.legend button:hover, .legend button:focus-visible { background: var(--surface-2); outline: none; }
.legend button[aria-pressed="false"] { opacity: .4; }
.sw { width: 12px; height: 12px; border-radius: 3px; display: inline-block; }
svg { width: 100%; height: auto; display: block; overflow: visible; }
.lbl { font-size: 13px; fill: var(--text-primary); paint-order: stroke; stroke: var(--surface-1); stroke-width: 4px; stroke-linejoin: round; }
.lbl .n { fill: var(--text-secondary); }
.link { fill: none; stroke-opacity: .38; transition: stroke-opacity .15s; }
.link.dim { stroke-opacity: .06; } .link.hot { stroke-opacity: .7; }
.node { fill: var(--node); } .node.origen { rx: 3; }
#tip { position: fixed; pointer-events: none; background: var(--surface-1); color: var(--text-primary);
  border: 1px solid var(--border); border-radius: 8px; padding: 8px 10px; font-size: 13px;
  box-shadow: 0 4px 14px rgba(0,0,0,.12); display: none; max-width: 320px; line-height: 1.4; }
#tip b { font-weight: 600; } #tip .m { color: var(--text-secondary); }
details { margin-top: 22px; font-size: 13px; }
summary { cursor: pointer; color: var(--text-secondary); }
table { border-collapse: collapse; margin-top: 10px; }
th, td { text-align: left; padding: 4px 12px 4px 0; border-bottom: 1px solid var(--border); }
td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
.nota { color: var(--text-secondary); font-size: 12px; margin-top: 16px; max-width: 900px; line-height: 1.45; }
</style>
</head>
<body>
<div class="viz-root">
  <h1>De dónde vienen las ventajas y hacia dónde van</h1>
  <p class="sub" id="sub"></p>
  <div class="legend" id="legend" role="group" aria-label="Filtrar por rol que falla primero"></div>
  <p class="nota-color">El color indica el rol que falla primero y viaja con cada flujo. Las barras oscuras del centro y de la derecha no son roles: son tipos de fallo y desenlaces.</p>
  <div class="cols"><div>Quién falla primero</div><div>Cómo falla</div><div>Cómo pierde la defensa</div></div>
  <svg id="chart" role="img" aria-label="Diagrama de flujo: rol que falla primero, cómo falla y cómo pierde la defensa"></svg>
  <details>
    <summary>Ver los datos en tabla</summary>
    <table id="tabla"><thead><tr><th>Quién falla primero</th><th>Cómo falla</th><th>Cómo pierde la defensa</th><th class="num">Acciones</th></tr></thead><tbody></tbody></table>
  </details>
  <p class="nota">Bloqueos directos con show, 10 partidos de la ACB 2025-26 (datos abiertos de SkillCorner). Solo acciones que acaban en fracaso defensivo en la Fase 1 o en la Fase 2. El responsable es el rol del primer fallo de toda la acción; si nadie ha fallado antes, lo decide cómo se cierra la Fase 1. Reglas completas: marco_teorico.md, sección 9.</p>
  <div id="tip" role="tooltip"></div>
</div>
<script>
const D = /*DATOS*/null;
const COLOR = {'Defensor del bloqueador':'--series-1','Defensor del balón':'--series-2','Next':'--series-3',
  'Last':'--series-4','Goalkeeper':'--series-5','Sin rol':'--series-6','Sin responsable':'--series-none'};
const css = v => getComputedStyle(document.querySelector('.viz-root')).getPropertyValue(v).trim();
const activos = new Set(D.roles);
document.getElementById('sub').textContent =
  `${D.n_fracasos} de ${D.n_total} bloqueos con show acaban en fracaso defensivo. El grosor de cada flujo es el número de acciones. Pasa el ratón por un flujo o un bloque para ver el detalle; pulsa un rol para aislarlo.`;

// Leyenda (filtro por rol)
const lg = document.getElementById('legend');
D.roles.forEach(r => {
  const b = document.createElement('button');
  b.setAttribute('aria-pressed', 'true');
  const sinr = r === 'Sin responsable';
  b.innerHTML = `<span class="sw" style="background:var(${COLOR[r]});${sinr ? 'outline:1.5px dashed var(--text-secondary);outline-offset:-1.5px' : ''}"></span>${r}`;
  b.onclick = () => { activos.has(r) ? activos.delete(r) : activos.add(r);
    if (!activos.size) D.roles.forEach(x => activos.add(x));
    [...lg.children].forEach((x, i) => x.setAttribute('aria-pressed', activos.has(D.roles[i])));
    dibujar(); };
  lg.appendChild(b);
});

const tip = document.getElementById('tip');
function mostrar(e, html) { tip.innerHTML = html; tip.style.display = 'block';
  const x = Math.min(e.clientX + 14, innerWidth - tip.offsetWidth - 8);
  tip.style.left = x + 'px'; tip.style.top = (e.clientY + 14) + 'px'; }
function ocultar() { tip.style.display = 'none'; }

function dibujar() {
  const svg = document.getElementById('chart');
  const W = 1100, H = 560, NW = 14, GAP = 12, LBLW = 210;
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  svg.innerHTML = '';
  const enl = D.enlaces.filter(l => activos.has(l.origen));
  const nodos = D.nodos.map(n => ({...n, entra: 0, sale: 0}));
  const byId = Object.fromEntries(nodos.map(n => [n.id, n]));
  enl.forEach(l => { byId[l.de].sale += l.n; byId[l.a].entra += l.n; });
  nodos.forEach(n => n.v = Math.max(n.entra, n.sale));
  const vis = nodos.filter(n => n.v > 0);
  const xs = [LBLW, W / 2 - NW / 2, W - LBLW - NW];
  const total = enl.filter(l => l.de.startsWith('o:')).reduce((s, l) => s + l.n, 0);
  const maxN = Math.max(...[0, 1, 2].map(c => vis.filter(n => n.col === c).length));
  const k = (H - GAP * (maxN - 1) - 20) / total;
  [0, 1, 2].forEach(c => { let y = 10;
    vis.filter(n => n.col === c).forEach(n => { n.x = xs[c]; n.y = y; n.h = Math.max(2, n.v * k); n.oy = y; n.iy = y; y += n.h + GAP; }); });

  const ns = 'http://www.w3.org/2000/svg';
  const g = (tag, attrs, parent = svg) => { const el = document.createElementNS(ns, tag);
    Object.entries(attrs).forEach(([a, v]) => el.setAttribute(a, v)); parent.appendChild(el); return el; };
  const gl = g('g', {});
  // Enlaces: ordenados para que no se crucen dentro de cada nodo
  const orden = id => nodos.findIndex(n => n.id === id);
  enl.sort((a, b) => orden(a.de) - orden(b.de) || orden(a.a) - orden(b.a));
  const caminos = [];
  enl.forEach(l => {
    const s = byId[l.de], t = byId[l.a], w = l.n * k;
    const y0 = s.oy + w / 2, y1 = t.iy + w / 2; s.oy += w; t.iy += w;
    const x0 = s.x + NW, x1 = t.x, xm = (x0 + x1) / 2;
    const p = g('path', {d: `M${x0},${y0} C${xm},${y0} ${xm},${y1} ${x1},${y1}`, class: 'link',
      stroke: `var(${COLOR[l.origen]})`, 'stroke-width': Math.max(1, w)}, gl);
    p.dataset.origen = l.origen;
    p.addEventListener('mousemove', e => { realzar(x => x === p);
      mostrar(e, `<b>${l.n} acciones</b><br>${l.origen}<br><span class="m">${s.nombre} → ${t.nombre}</span>`); });
    p.addEventListener('mouseleave', () => { realzar(null); ocultar(); });
    caminos.push({p, l});
  });
  function realzar(f) { caminos.forEach(({p}) => { p.classList.toggle('dim', !!f && !f(p)); p.classList.toggle('hot', !!f && f(p)); }); }

  vis.forEach(n => {
    const fill = n.col === 0 ? `var(${COLOR[n.nombre]})` : null;
    const r = g('rect', {x: n.x, y: n.y, width: NW, height: n.h, rx: 3, class: 'node', ...(fill ? {style: `fill:${fill}`} : {})});
    const pct = Math.round(100 * n.v / total);
    const lado = n.col === 0 ? {x: n.x - 8, a: 'end'} : n.col === 2 ? {x: n.x + NW + 8, a: 'start'} : {x: n.x + NW + 8, a: 'start'};
    const t = g('text', {x: lado.x, y: n.y + n.h / 2, 'text-anchor': lado.a, 'dominant-baseline': 'middle', class: 'lbl'});
    t.textContent = n.nombre + ' ';
    const s = g('tspan', {class: 'n'}, t); s.textContent = `${n.v} · ${pct} %`;
    const hit = g('rect', {x: n.x - 4, y: n.y - 2, width: NW + 8, height: n.h + 4, fill: 'transparent'});
    const enter = e => { realzar(p => { const l = caminos.find(c => c.p === p).l; return l.de === n.id || l.a === n.id
        || (n.col === 0 && l.origen === n.nombre); });
      mostrar(e, `<b>${n.nombre}</b><br>${n.v} acciones (${pct} % de los fracasos mostrados)`); };
    [hit, t].forEach(el => { el.addEventListener('mousemove', enter); el.addEventListener('mouseleave', () => { realzar(null); ocultar(); }); });
  });
}
dibujar();

// Tabla
const tb = document.querySelector('#tabla tbody');
D.tabla.forEach(r => { const tr = document.createElement('tr');
  tr.innerHTML = `<td>${r.origen}</td><td>${r.como}</td><td>${r.des}</td><td class="num">${r.n}</td>`; tb.appendChild(tr); });
</script>
</body>
</html>
'''

if __name__ == '__main__':
    main(*sys.argv[1:3])
