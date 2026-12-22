# T152c 세 번째: 용암·Goal·연료·반사판만 국소 탐색(ev4 + 띠). python t152c_lv5.py <in.json> <seed> <secs> <out.json>
import sys, json, time, copy, numpy as np, t152c_g4 as G, t152c_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; r = np.random.default_rng(int(sys.argv[2])); t0 = time.time(); best = (G.ev(l), l); print('start', best[0], flush=True)
while time.time() - t0 < float(sys.argv[3]):
    l2 = copy.deepcopy(best[1]); k = r.integers(0, 6)
    if k <= 1: p = l2['planets'][3]; p['p'] = g.rd(np.array(p['p']) + r.normal(0, 30 if k == 0 else 10, 2))
    elif k == 2: l2['fuel'] = round(float(np.clip(l2['fuel'] + r.choice([-1, 1])*.0167, .1, .2)), 4)
    elif k == 3: l2['G'] = g.rd(np.array(l2['G']) + r.normal(0, 12, 2))
    elif k == 4: q = l2['refl'][0]; q['p'] = g.rd(np.array(q['p']) + r.normal(0, 10, 2)); q['ang'] = round(q['ang'] + r.normal(0, .08), 4)
    else: l2['planets'][3]['cls'] = int(r.integers(0, 2))
    if not g.ok(dict(l2, fuel=.3)): continue
    e = G.ev(l2)
    if e[0] > best[0][0]: best = (e, l2); print(round(time.time() - t0), round(e[0], 4), e[1], flush=True)
json.dump([[dict(s=best[0][0]), best[1], S]], open(sys.argv[4], 'w')); print('end', best[0])
