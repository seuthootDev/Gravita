# T152i 둘째 바퀴: c1 본 맵에서 강화 설치탄(자기꼬리 영역)만 다시 놓기 — 허리케인 고리와 GAP px 이상 떨어지게 → Goal 다시 → score
# python t152i_redp.py <seed> <secs> [in.json] → t152i_rd_<seed>.json
import sys, json, time, copy, os, numpy as np, t152i_g as g
seed, secs = int(sys.argv[1]), float(sys.argv[2]); fin = sys.argv[3] if len(sys.argv) > 3 else 't152i_c1.json'
o0, l0, S0 = json.load(open(fin))[0]; r = np.random.default_rng(seed); t0 = time.time(); GAP = float(os.environ.get('GAP', 20)); C = []; n = 0
HU = l0['storm'][0]; RING = HU['r']*g.M.HURR_RING
def gap(l): t = l['turret'][g.DP]; return g.dist(HU['p'], g.dep_c(t)) - RING - t['dep']['r']
q, T = g.xy(dict(l0, turret=l0['turret'][:2]), S0); kh = min(range(len(T)), key=lambda k: np.hypot(*(T[k, :2] - g.V_(HU['p']))))
print('kh', kh, 'len', len(T), 'res', q['res'][0])
while time.time() - t0 < secs:
    n += 1; l = copy.deepcopy(l0); l['turret'] = l['turret'][:2]; l.pop('G', None)
    kd = g.st_dp(r, l, S0, kh + int(r.integers(0, 60)))
    if kd is None or gap(l) < GAP: continue
    if not g.st_G(r, l, S0, kd): continue
    o = g.score(l); o['gap'] = round(gap(l)); C.append((o, l, o.get('sol', S0))); print(len(C), n, round(o['s'], 4), {k: o.get(k) for k in ('gap', 'n', 'Lw', 'g0', 'g1', 'Lc', 'i2', 'i1', 'ch', 'band')}, flush=True)
C.sort(key=lambda x: -x[0]['s']); print('tried', n, 'built', len(C), g.FAIL); json.dump(C[:6], open(f't152i_rd_{seed}.json', 'w'))
