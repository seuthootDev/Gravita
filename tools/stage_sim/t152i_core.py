# T152i 둘째 바퀴: 본 맵 1 코어 창 좁히기 — 확산 봉인탄(SE)·연사(LA) 자리/박자만 흔들어 Lc(코어 창) 낮추고 score
# python t152i_core.py <seed> <secs> <in.json> [i] → t152i_co_<seed>.json
import sys, json, time, copy, os, numpy as np, t152i_g as g
seed, secs, fin = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]; ii = int(sys.argv[4]) if len(sys.argv) > 4 else 0
o0, l0, S0 = json.load(open(fin))[ii]; r = np.random.default_rng(seed); t0 = time.time(); C = []; n = 0; N = r.normal
def Lc(l): return float((g.grid(l, 1)[3] == 17).any(1).mean())
print('base Lc', Lc(l0), 'time', round(time.time() - t0, 2), flush=True)
while time.time() - t0 < secs:
    n += 1; l = copy.deepcopy(l0); se = l['turret'][g.SE]; la = l['turret'][g.LA]
    se['phase'] = round(r.uniform(0, 4), 4) if r.random() < .5 else round((se['phase'] + N(0, .3)) % 4, 4)
    if r.random() < .5: se['p'] = g.rd(g.V_(se['p']) + N(0, 25, 2)); se['aim'] = round(se['aim'] + N(0, 5), 2); se['reach'] = round(float(se['reach'] + N(0, 15)), 1)
    if r.random() < .3: la['phase'] = round((la['phase'] + N(0, .2)) % 4, 4)
    if not g.ok(l): continue
    c = Lc(l)
    if not (.15 <= c <= .34): continue
    if g.go(l, [[x] for x in l['S1']], 1)['res'][0] != 17 and not any(True for _ in []): pass
    o = g.score(l); C.append((o, l, o.get('sol', S0))); print(len(C), n, round(o['s'], 4), {k: o.get(k) for k in ('gap', 'n', 'Lw', 'g0', 'g1', 'Lc', 'i2', 'i1', 'ch', 'band')}, flush=True)
C.sort(key=lambda x: -x[0]['s']); print('tried', n, 'kept', len(C)); json.dump(C[:6], open(f't152i_co_{seed}.json', 'w'))
