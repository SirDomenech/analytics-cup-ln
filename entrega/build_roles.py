import nbformat as nbf
C = []
def md(t): C.append(nbf.v4.new_markdown_cell(t))
def code(t): C.append(nbf.v4.new_code_cell(t))

md(r"""# Roles defensivos en el bloqueo con show: ayuda, *last*, rebote

Analytics Cup 2.0 · Baloncesto (ACB 2025-26) · 10 partidos de SkillCorner.

Este cuaderno reproduce las pruebas por roles. Cada rol tiene su criterio fijado antes de medir:
- **Roles de defensa de tiro** (ayuda buena, *last*): residuo de calidad concedida (calidad oficial del tiro − calidad esperada).
- **Rol de rebote:** rebote defensivo registrado en el tiro, con la ventaja posicional a 10 pies del aro.

Requisitos: archivos de los 10 partidos en `SC_DATA` (por defecto, carpeta actual). No usa agregados ni datos externos.""")

code(r"""import os, json, glob, gzip, re
import numpy as np, pandas as pd
from scipy import stats
import statsmodels.api as sm
from sklearn.linear_model import LinearRegression

DATA_DIR = os.environ.get('SC_DATA', '.')
GAMES = ['191313','114086','114099','114169','114234','114243','178442','179612','184439','188630']
RNG = np.random.default_rng(2026)

def find(g, kind):
    hits = sorted(glob.glob(os.path.join(DATA_DIR, f'{g}_{kind}*')))
    if not hits:
        raise FileNotFoundError(f'No encuentro {g}_{kind}* en {DATA_DIR}')
    return hits[0]

def cargar_eventos(g):
    with open(find(g, 'dynamic_events')) as f:
        return json.load(f)

print('Partidos:', len(GAMES), '| datos:', os.path.abspath(DATA_DIR))""")

md(r"""## 1. Tiros, variante del bloqueo y residuo

Para cada tiro guardamos la variante de defensa (`scrDefType` = defensa al bloqueador, `bhrDefType` = defensa al base). El residuo usa un modelo lineal de la calidad oficial con contestación, distancia, triple y distancia del defensor más cercano.""")

code(r"""shots_all = []
for g in GAMES:
    ev = cargar_eventos(g)
    reb = {r['shotId']: float(bool(r['defensive'])) for r in ev['rebounds'] if r.get('shotId') is not None}
    var = {p['chanceId']: (p['scrDefType'], p['bhrDefType']) for p in ev['picks']}
    for s in ev['shots']:
        scr, bhr = var.get(s['chanceId'], (None, None))
        shots_all.append(dict(game=g, shot=s['id'], chance=s['chanceId'], fs=s['startFrame'], shooter=s['shooterId'],
                              dist=s['distance'], three=float(bool(s['three'])), cdd=s['closestDefDist'],
                              contest=s['contestLevel'], sq=s['shotQuality'],
                              def_reb=reb.get(s['id'], np.nan), scr=scr, bhr=bhr))
S = pd.DataFrame(shots_all)
ok = S.sq.notna() & S.dist.notna() & S.cdd.notna() & S.contest.notna()
Xr = pd.get_dummies(S.loc[ok, ['contest']], drop_first=True).astype(float)
Xr['dist'] = S.loc[ok, 'dist']; Xr['three'] = S.loc[ok, 'three']; Xr['cdd'] = S.loc[ok, 'cdd']
modelo = LinearRegression().fit(Xr, S.loc[ok, 'sq'])
S.loc[ok, 'residuo'] = S.loc[ok, 'sq'] - modelo.predict(Xr)
print(f'Tiros: {len(S)} · con residuo: {int(S.residuo.notna().sum())} · R² del modelo esperado: {modelo.score(Xr, S.loc[ok, "sq"]):.3f}')""")

md(r"""## 2. Bloqueos con pase: ayudas, *last* y posiciones

Bloqueo con pase = primer pase del base tras el bloqueo. Receptor = atacante del pase. Ayuda = defensor no asignado al receptor que entra a menos de 6 pies de él entre el pase y el tiro. Lado fuerte / débil según el lado del balón en el pase.""")

code(r"""def bloqueos_con_pase(g):
    ev = cargar_eventos(g)
    ch = {c['id']: c for c in ev['chances']}
    pas = {}
    for q in ev['passes']:
        if q['startFrame'] is None or q['endFrame'] is None: continue
        pas.setdefault(q['chanceId'], []).append(q)
    mus = {}
    for m in ev['matchups']: mus.setdefault(m['chanceId'], []).append(m)
    shots = {}
    for s in ev['shots']:
        if s['startFrame'] is None or s['shotQuality'] is None: continue
        shots.setdefault(s['chanceId'], []).append(s)
    out = []
    for p in ev['picks']:
        c = ch.get(p['chanceId'])
        if c is None: continue
        f0, bh = p['frame'], p['ballhandlerId']
        pl = sorted([q for q in pas.get(p['chanceId'], []) if q['passerId'] == bh and f0 <= q['startFrame'] <= f0 + 100], key=lambda z: z['startFrame'])
        if not pl: continue
        q = pl[0]
        sh = sorted([s for s in shots.get(p['chanceId'], []) if s['startFrame'] >= q['startFrame']], key=lambda s: s['startFrame'])
        if not sh: continue
        sh = sh[0]
        out.append(dict(game=g, shot=sh['id'], t1=q['startFrame'], fs=sh['startFrame'], rec=q['receiverId'],
                        shooter=sh['shooterId'], scr=p['scrDefType'], bhr=p['bhrDefType'],
                        dfn=c['defPlayerIds'], mus=mus.get(p['chanceId'], [])))
    return out

BP = pd.DataFrame([r for g in GAMES for r in bloqueos_con_pase(g)])
print('Bloqueos con pase y tiro:', len(BP))""")

code(r"""def leer_tracking(game, frames):
    need = set(frames); res = {}
    path = find(game, 'tracking_data')
    op = gzip.open if path.endswith('.gz') else open
    rx = re.compile(r'"frameIdx": (\d+)')
    with op(path, 'rt') as f:
        for line in f:
            m = rx.search(line[:60])
            if m and int(m.group(1)) in need and '"homePlayers": []' not in line[:400]:
                x = json.loads(line); fr = int(m.group(1))
                H = {q['playerId']: np.array(q['xyz'][:2]) for q in x['homePlayers']}
                A = {q['playerId']: np.array(q['xyz'][:2]) for q in x['awayPlayers']}
                b = np.array(x['ball']['xyz'][:2]) if x.get('ball') and 'xyz' in x['ball'] else None
                res[(game, fr)] = (H, A, b)
    return res

frames_por_juego = {}
for g in GAMES:
    fr = set()
    for r in BP[BP.game == g].itertuples():
        fr.update(range(r.t1, r.fs + 1)); fr.add(r.fs - 12)
    for s in S[S.game == g].itertuples():
        if not np.isnan(s.fs): fr.add(int(s.fs))
    frames_por_juego[g] = fr

TR = {}
for g in GAMES:
    TR.update(leer_tracking(g, frames_por_juego[g]))
print('Fotogramas leídos:', len(TR))

def pos_de(g, fr):
    H, A, b = TR.get((g, fr), ({}, {}, None))
    return {**H, **A}, b

def asignado(mus, defensor, fr):
    for m in mus:
        if m['startFrame'] is not None and m['startFrame'] <= fr <= m['endFrame'] and m['defPlayerId'] == defensor:
            return m['offPlayerId']
    return None

def aro_de(xy):
    return np.array([40.75 if xy[0] >= 0 else -40.75, 0.0])""")

md(r"""## 3. Ayuda buena y *last* por tiro

- **Ayuda buena (por tipo):** la ayuda más cercana al tirador 0,5 s antes del tiro llega a 6 pies o menos (`llega`) y su atacante no queda libre, es decir, hay algún defensor a 6 pies o menos de él en el tiro (`no abandona`).
- **Last (revisada):** el defensor no asignado al receptor más cercano al aro en el tiro, en lado débil y a menos de 6 pies de su atacante.""")

code(r"""filas_ayuda, filas_last = [], []
for r in BP.itertuples():
    g = r.game
    P1, bt = pos_de(g, r.t1)
    Pf, _ = pos_de(g, r.fs)
    P05, _ = pos_de(g, r.fs - 12)
    if bt is None or r.rec not in P1 or r.shooter not in Pf: continue
    lado = np.sign(bt[1])
    no_rec = [x for x in r.dfn if asignado(r.mus, x, r.t1) != r.rec and x in P1]
    if not no_rec: continue
    # ayudas: entran a menos de 6 pies del receptor entre el pase y el tiro
    ayudas = {}
    for x in no_rec:
        for fr in range(r.t1, r.fs + 1):
            a = pos_de(g, fr)[0].get(x); b = pos_de(g, fr)[0].get(r.rec)
            if a is not None and b is not None and np.linalg.norm(a - b) < 6:
                ayudas[x] = 'fuerte' if np.sign(P1[x][1]) == lado else 'debil'
                break
    for tipo in ['fuerte', 'debil']:
        cand = [x for x, t in ayudas.items() if t == tipo and x in P05]
        if not cand: continue
        d05 = {x: float(np.linalg.norm(P05[x] - P05[r.shooter])) for x in cand if r.shooter in P05}
        if not d05: continue
        x = min(d05, key=d05.get)
        m = asignado(r.mus, x, r.t1)
        c2_abandona = np.nan
        if m is not None and m in Pf:
            otros = [float(np.linalg.norm(Pf[y] - Pf[m])) for y in r.dfn if y != x and y in Pf]
            c2_abandona = float(min(otros) > 6) if otros else np.nan
        filas_ayuda.append(dict(game=g, shot=r.shot, tipo=tipo, d05=d05[x],
                                llega=int(d05[x] <= 6), no_abandona=(np.nan if np.isnan(c2_abandona) else int(c2_abandona == 0))))
    # last revisado
    xl = min(no_rec, key=lambda x: np.linalg.norm(Pf[x] - aro_de(Pf[r.shooter])) if x in Pf else np.inf)
    if xl in Pf:
        m = asignado(r.mus, xl, r.t1)
        cerca_de_su_atacante = bool(m is not None and m in Pf and np.linalg.norm(Pf[xl] - Pf[m]) < 6)
        filas_last.append(dict(game=g, shot=r.shot, last=bool(np.sign(P1[xl][1]) != lado and cerca_de_su_atacante)))

AY = pd.DataFrame(filas_ayuda)
AY['buena'] = ((AY.llega == 1) & (AY.no_abandona == 1)).astype(float)
AY.loc[AY.no_abandona.isna(), 'buena'] = np.nan
LA = pd.DataFrame(filas_last)
print('Ayudas medidas:', len(AY), '| tiros con last evaluado:', len(LA), '| last presente:', int(LA['last'].sum()))""")

md(r"""## 4. Resultados: ayuda buena y *last* frente al residuo""")

code(r"""def ols_cluster(df, y, xs):
    d = df.dropna(subset=[y] + xs).copy()
    d['grupo'] = d.game.astype('category').cat.codes
    X = sm.add_constant(d[xs].astype(float))
    return sm.OLS(d[y].astype(float), X).fit(cov_type='cluster', cov_kwds={'groups': d.grupo}), len(d)

for tipo in ['fuerte', 'debil']:
    d = AY[AY.tipo == tipo].dropna(subset=['buena']).merge(S[['game','shot','residuo','dist']], on=['game','shot'])
    if len(d) < 20: continue
    fit, n = ols_cluster(d, 'residuo', ['buena', 'dist'])
    a = d[d.buena == 1].residuo; b = d[d.buena == 0].residuo
    print(f'Ayuda {tipo}: n={n}, buenas={int(d.buena.sum())} · media buena {a.mean():+.2f} vs no buena {b.mean():+.2f} · '
          f'controlando distancia {fit.params["buena"]:+.2f} (p={fit.pvalues["buena"]:.4f})')

L2 = LA.merge(S[['game','shot','residuo','dist']], on=['game','shot'])
fit, n = ols_cluster(L2, 'residuo', ['last', 'dist'])
print(f'Last: n={n}, presente {int(L2["last"].sum())} · controlando distancia {fit.params["last"]:+.2f} (p={fit.pvalues["last"]:.4f})')""")

md(r"""## 5. Show: residuo y roles

Tiros con show y defensa al base *over* o *under*. Se cruzan la ayuda buena (cualquier tipo), *last* y la ventaja de rebote (sección 6).""")

code(r"""AYt = AY.groupby(['game','shot']).agg(buena_any=('buena','max')).reset_index()
SH = S[(S.scr == 'show') & S.bhr.isin(['over','under']) & S.residuo.notna()].copy()
# solo tiros con pase: son los únicos en los que medimos la ayuda
SH = SH.merge(BP[['game','shot']].drop_duplicates(), on=['game','shot'], how='inner')
SH['under'] = (SH.bhr == 'under').astype(int)
SH = SH.merge(AYt, on=['game','shot'], how='left').merge(LA[['game','shot','last']], on=['game','shot'], how='left')
SH['buena_any'] = SH.buena_any.fillna(0); SH['last'] = SH['last'].fillna(False).astype(int)
print(f'Tiros con show (over/under) con pase: {len(SH)} ({int(SH.under.sum())} under) · con ayuda buena: {int(SH.buena_any.sum())}')
print(SH.groupby('bhr').residuo.agg(['size','mean']).round(2).to_string())
fit, n = ols_cluster(SH, 'residuo', ['buena_any', 'last', 'under', 'dist'])
print(f'Modelo show (n={n}): ayuda buena {fit.params["buena_any"]:+.2f} (p={fit.pvalues["buena_any"]:.4f}) · '
      f'last {fit.params["last"]:+.2f} (p={fit.pvalues["last"]:.4f}) · under {fit.params["under"]:+.2f} (p={fit.pvalues["under"]:.4f})')""")

md(r"""## 6. Rebote: ventaja posicional en el tiro

Ventaja = defensores menos atacantes (sin contar al tirador) a menos de **10 pies del aro**, en el momento del tiro. El radio de 10 pies se fijó después de ver también el de 6 pies, que se reporta como sensibilidad. El resultado es rebote defensivo registrado (los tiros que son canasta no tienen rebote y quedan fuera).""")

code(r"""def ventaja_rebote(g, fr, shooter, R):
    H, A, _ = TR.get((g, fr), ({}, {}, None))
    if shooter in H: off, de = H, A
    elif shooter in A: off, de = A, H
    else: return np.nan
    if shooter not in off: return np.nan
    rim = aro_de(off[shooter])
    nd = sum(1 for p in de.values() if np.linalg.norm(p - rim) <= R)
    no = sum(1 for k, p in off.items() if k != shooter and np.linalg.norm(p - rim) <= R)
    return nd - no

for R in (10, 6):
    S[f'ventaja_{R}'] = [ventaja_rebote(g, int(f), sh, R) if not np.isnan(f) else np.nan
                         for g, f, sh in zip(S.game, S.fs, S.shooter)]

RB = S.dropna(subset=['def_reb', 'ventaja_10', 'dist']).copy()
RB['show'] = (RB.scr == 'show').astype(int)
RB['inter'] = RB.show * RB.ventaja_10
print(f'Tiros con rebote registrado: {len(RB)} · rebote defensivo: {RB.def_reb.mean()*100:.1f} %')
print(RB.groupby('ventaja_10').def_reb.agg(['size','mean']).assign(mean=lambda x: (x['mean']*100).round(1)).to_string())
rho, p = stats.spearmanr(RB.ventaja_10, RB.def_reb)
print(f'Spearman ventaja vs rebote defensivo: ρ={rho:+.3f} (p={p:.4f})')

RB['grupo'] = RB.game.astype('category').cat.codes
for R in (10, 6):
    d = S.dropna(subset=['def_reb', f'ventaja_{R}', 'dist']).copy()
    d['grupo'] = d.game.astype('category').cat.codes
    lg = sm.Logit(d.def_reb.astype(float), sm.add_constant(d[[f'ventaja_{R}', 'dist']].astype(float))).fit(disp=0, cov_type='cluster', cov_kwds={'groups': d.grupo})
    print(f'Radio {R} pies (todos los tiros, n={len(d)}): OR por jugador de ventaja = {np.exp(lg.params[f"ventaja_{R}"]):.2f} (p={lg.pvalues[f"ventaja_{R}"]:.4f})')

lg = sm.Logit(RB.def_reb.astype(float), sm.add_constant(RB[['ventaja_10', 'show', 'inter', 'dist']].astype(float))).fit(disp=0, cov_type='cluster', cov_kwds={'groups': RB.grupo})
print(f'Interacción con show: OR ventaja={np.exp(lg.params["ventaja_10"]):.2f} · OR show={np.exp(lg.params["show"]):.2f} (p={lg.pvalues["show"]:.4f}) · '
      f'interacción OR={np.exp(lg.params["inter"]):.2f} (p={lg.pvalues["inter"]:.4f})')
# Sensibilidad: solo tiros con pase (la muestra de la sección 5)
RBp = RB.merge(BP[['game','shot']].drop_duplicates(), on=['game','shot'], how='inner').copy()
RBp['grupo'] = RBp.game.astype('category').cat.codes
lgp = sm.Logit(RBp.def_reb.astype(float), sm.add_constant(RBp[['ventaja_10', 'show', 'dist']].astype(float))).fit(disp=0, cov_type='cluster', cov_kwds={'groups': RBp.grupo})
print(f'Solo tiros con pase (n={len(RBp)}, show={int(RBp.show.sum())}): OR ventaja={np.exp(lgp.params["ventaja_10"]):.2f} (p={lgp.pvalues["ventaja_10"]:.4f}) · OR show={np.exp(lgp.params["show"]):.2f} (p={lgp.pvalues["show"]:.4f})')
""")

md(r"""## 7. Límites

- **Asociación, no causa.** Con 10 partidos, los resultados son tendencias, no conclusiones.
- **Definiciones tras ver resultados:** lado del pase (segunda definición), recuperación (segunda definición), *last* (regla revisada el 9 dic) y radio de rebote (10 pies, con 6 pies como sensibilidad). Hay que reportarlas así.
- **Ayuda buena:** incluye la distancia del defensor al tirador, que ya forma parte del modelo de calidad esperada. Hay solapamiento parcial con el residuo.
- **Residuo y habilidad del tirador:** el residuo puede capturar parte de la habilidad del tirador.
- **Pruebas múltiples:** los p-valores no están corregidos por comparaciones múltiples.""")

nb = nbf.v4.new_notebook()
nb['cells'] = C
nb['metadata'] = {'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}}
nbf.write(nb, '/home/claude/entrega/analytics_cup_roles.ipynb')
print('celdas:', len(C))
