# T132i 지역 탐색: python t132i_loc.py <in.json> <out.json> <secs> [seed]  — 위치·연료·속도·폭풍 흔들기, 점수 = 두 갈래 균형 × 우회 적음 × 화염/급유선 끔 차이 × 창 ≤ 60%
import sys, json, copy, time, numpy as np, t132i_s as S
l0 = json.load(open(sys.argv[1])); l0 = l0[0][1] if isinstance(l0, list) else l0
for k in ('_dn',): l0.pop(k, None)
secs = float(sys.argv[3]); r = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 0)
def score(l):
    s = S.evals(l)
    if not s or s['idle']: return 0, s
    ax, res, used, br = S.lattice(S.without(l, 'fire')); W0 = S.lattice(l)[1] == 1; W1 = res == 1
    s['d_fire'] = round(float((W0 ^ W1).sum()/max(W0.sum(), 1)), 3)
    W2 = S.lattice(S.without(l, 'tanker'))[1] == 1; s['d_tank'] = round(float((W0 ^ W2).sum()/max(W0.sum(), 1)), 3)
    v = s['score2'] * min(1, s['d_fire']*4) * min(1, s['d_tank']*3)**2
    return v, s
def mut(l):
    q = copy.deepcopy(l); k = r.integers(8)
    if k < 5:
        p = q['planets'][k]; p['p'] = (p['p'][0] + r.normal(0, 25), p['p'][1] + r.normal(0, 25))
        if p.get('ab') == 'sprite' and r.random() < .5: p['fan'] = round(p['fan'] + r.normal(0, 15), 1)
        if p.get('ab') == 'frb' and r.random() < .5: p['phase'] = round((p['phase'] + r.normal(0, .3)) % 3, 2)
    elif k == 5: q['fuel'] = round(float(np.clip(q['fuel'] + r.normal(0, .04), .3, .95)), 2); q['v0'] = (q['v0'][0] + r.normal(0, 8), 0.0)
    elif k == 6:
        g = q['geo'][0]; g['r'] = round(float(np.clip(g['r'] + r.normal(0, 5), 40, 100)), 1); g['flip'] = round(float(np.clip(g['flip'] + r.normal(0, .08), .8, 2.0)), 2)
    else:
        t = q['turret'][0]; t['phase'] = round((t['phase'] + r.normal(0, .15)) % 5, 2); t['p'] = (t['p'][0] + r.normal(0, 20), t['p'][1]); t['aim'] = round(t['aim'] + r.normal(0, 4), 2)
    return q
best, bs = score(l0); print('start', round(best, 1), bs, flush=True); cur = l0; t0 = time.time(); n = 0
while time.time() - t0 < secs:
    n += 1; q = mut(cur)
    if r.random() < .3: q = mut(q)
    v, s = score(q)
    if v > best:
        best, cur = v, q; print(n, round(v, 1), {k: s[k] for k in ('W', 'gup', 'gdn', 'gnone', 'n2free', 'nA2', 'top', 'Lw', 'fuel_ok', 'd_fire', 'd_tank')}, flush=True)
        json.dump(cur, open(sys.argv[2], 'w'), default=float)
print('n', n, 'best', best)
