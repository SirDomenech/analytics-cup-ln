"""Build the data files behind the "Defense ratings by role" dashboard.

Inputs
  - jugador_rol_acciones.csv : one row per (show action, role, player); `primer` = 1 when that role failed first
  - shows_roles_fases.csv    : one row per show action (615)
  - SkillCorner `*_dynamic_events*.json` (picks: bhrDefType / scrDefType) for the coverage table
  - roster.csv (private, names and positions)  -> only needed for the named, private version

Outputs (in --out)
  ratings.csv, roles.csv, coverage.csv   (and roster.csv is only read, never written)
  With --anonymous: player names become "Player 01...", teams "Team A...", positions are dropped.

Method (see documentation/12_dashboard_and_videos.md)
  rate      = first failures / actions in the role
  adjusted  = (first failures + K * role rate) / (actions + K), K = 10
  rating    = 5 - number of quintile cuts (20/40/60/80 %) of the adjusted rate that the player's value exceeds;
              cuts come from official players (10+ actions), or from all shown players if fewer than 8 are official
  shown     = 5+ actions in the role; official = 10+; 5-9 = indicative
"""
import argparse, glob, json, re, string
import numpy as np, pandas as pd

K = 10
ROLE = {'BD': 'Ball defender', 'SD': 'Screener defender', 'N': 'Next', 'GK': 'Goalkeeper', 'L': 'Last'}

def wilson(f, n, z=1.96):
    if n == 0:
        return 0.0, 0.0
    p = f / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)

def build(acc, roster):
    acc = acc[acc.rol.isin(ROLE)]
    roles = acc.groupby('rol').agg(actions=('primer', 'size'), first_failures=('primer', 'sum')).reset_index()
    roles['rate'] = (100 * roles.first_failures / roles.actions).round(1)
    roles['share'] = (100 * roles.first_failures / roles.first_failures.sum()).round(1)
    roles.insert(1, 'role_name', roles.rol.map(ROLE))
    roles = roles.rename(columns={'rol': 'role'})
    avg = dict(zip(roles.role, 100 * roles.first_failures / roles.actions))

    pr = acc.groupby(['playerId', 'rol']).agg(actions=('primer', 'size'), first_failures=('primer', 'sum')).reset_index()
    pr = pr.rename(columns={'rol': 'role'})
    pr = pr[pr.actions >= 5].copy()
    pr['first_failure_rate'] = (100 * pr.first_failures / pr.actions).round(1)
    ci = [wilson(f, n) for f, n in zip(pr.first_failures, pr.actions)]
    pr['ci_low'] = [round(max(c[0], 0.0), 1) for c in ci]
    pr['ci_high'] = [round(c[1], 1) for c in ci]
    pr['role_avg_rate'] = pr.role.map(avg).round(1)
    pr['adjusted_rate'] = ((pr.first_failures + K * pr.role_avg_rate / 100) / (pr.actions + K) * 100).round(1)
    adj_raw = (pr.first_failures + K * pr.role.map(avg) / 100) / (pr.actions + K) * 100   # unrounded, used for the rating bands
    pr['status'] = np.where(pr.actions >= 10, 'official', 'indicative')
    pr['role_name'] = pr.role.map(ROLE)
    rating = {}
    for role, g in pr.groupby('role'):
        ref = g[g.status == 'official'] if (g.status == 'official').sum() >= 8 else g
        cuts = np.quantile(adj_raw[ref.index], [.2, .4, .6, .8])
        for i, v in zip(g.index, adj_raw[g.index]):
            rating[i] = 5 - int((v > cuts).sum())
    pr['rating'] = pd.Series(rating)
    pr = pr.merge(roster, on='playerId', how='left')
    cols = ['playerId', 'player', 'team', 'position', 'role', 'role_name', 'actions', 'first_failures', 'first_failure_rate',
            'ci_low', 'ci_high', 'role_avg_rate', 'rating', 'status', 'adjusted_rate']
    return pr[cols].sort_values(['role', 'rating', 'adjusted_rate'], ascending=[True, False, True]), roles

def coverage(events_glob, acc, shows, ids):
    rows = []
    for f in glob.glob(events_glob, recursive=True):
        for p in json.load(open(f))['picks']:
            rows.append(dict(bd=p.get('ballhandlerDefId'), sd=p.get('screenerDefId'), bt=p.get('bhrDefType'), st=p.get('scrDefType')))
    P = pd.DataFrame(rows)
    out = []
    for role, idc, tc in [('BD', 'bd', 'bt'), ('SD', 'sd', 'st')]:
        a = P.dropna(subset=[idc]).copy()
        a[idc] = a[idc].astype(int)
        a = a[a[idc].isin(ids)].groupby([idc, tc]).size().reset_index(name='all_picks')
        a.columns = ['playerId', 'coverage', 'all_picks']
        a['role'] = role
        out.append(a)
    C = pd.concat(out)
    m = acc[acc.rol == 'BD'].merge(shows[['game', 'pick', 'bhrDefType']], on=['game', 'pick'])
    w = m.groupby(['playerId', 'bhrDefType']).agg(show_actions=('primer', 'size'), show_first_failures=('primer', 'sum')).reset_index()
    w = w.rename(columns={'bhrDefType': 'coverage'}); w['role'] = 'BD'
    s = acc[acc.rol == 'SD'].groupby('playerId').agg(show_actions=('primer', 'size'), show_first_failures=('primer', 'sum')).reset_index()
    s['role'] = 'SD'; s['coverage'] = 'show'
    C = C.merge(pd.concat([w, s]), on=['playerId', 'role', 'coverage'], how='left')
    C[['show_actions', 'show_first_failures']] = C[['show_actions', 'show_first_failures']].fillna(0).astype(int)
    return C[['playerId', 'role', 'coverage', 'all_picks', 'show_actions', 'show_first_failures']] \
        .sort_values(['playerId', 'role', 'all_picks'], ascending=[True, True, False])

def anonymise(ratings, cov):
    order = sorted(ratings.playerId.unique())
    pid = {p: f'P{i + 1:03d}' for i, p in enumerate(order)}
    teams = sorted(ratings.team.dropna().unique())
    tmap = {t: 'Team ' + (string.ascii_uppercase[i] if i < 26 else str(i)) for i, t in enumerate(teams)}
    r = ratings.copy()
    r['player'] = r.playerId.map(lambda p: 'Player ' + pid[p][1:])
    r['team'] = r.team.map(tmap)
    r['position'] = ''
    r['playerId'] = r.playerId.map(pid)
    c = cov.copy(); c['playerId'] = c.playerId.map(pid)
    return r, c, pid

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--res', default='resultados_marco')
    ap.add_argument('--events', default='data/skillcorner_open_data/json/**/*_dynamic_events*.json')
    ap.add_argument('--roster', required=True, help='private roster.csv: playerId,nombre,equipo,posicion_cancha')
    ap.add_argument('--out', required=True)
    ap.add_argument('--anonymous', action='store_true')
    a = ap.parse_args()
    acc = pd.read_csv(f'{a.res}/jugador_rol_acciones.csv')
    shows = pd.read_csv(f'{a.res}/shows_roles_fases.csv')
    ro = pd.read_csv(a.roster).rename(columns={'nombre': 'player', 'equipo': 'team', 'posicion_cancha': 'position'})
    ratings, roles = build(acc, ro)
    cov = coverage(a.events, acc, shows, set(ratings.playerId.astype(int)))
    if a.anonymous:
        ratings, cov, pid = anonymise(ratings, cov)
    import os; os.makedirs(a.out, exist_ok=True)
    ratings.to_csv(f'{a.out}/ratings.csv', index=False)
    roles.to_csv(f'{a.out}/roles.csv', index=False)
    cov.to_csv(f'{a.out}/coverage.csv', index=False)
    print('ratings', len(ratings), 'players', ratings.playerId.nunique(), '| coverage rows', len(cov))
