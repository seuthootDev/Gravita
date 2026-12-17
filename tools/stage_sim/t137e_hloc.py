# T137e 깔때기 국소 탐색: python t137e_hloc.py <in.json> <out.json> <secs>
import sys, json, time, copy, numpy as np, t137e_horn as Hn, t137e_fin as F
P = json.load(open(sys.argv[1])); r = np.random.default_rng(0); sub = F.ent[::10]; t0 = time.time()
def sc(P):
    for p in P['ln2']:
        if np.hypot(p[0] - F.G0[0], p[1] - F.G0[1]) < 240: return -1, 0, 0
    ok, pl = Hn.evalP(Hn.build(P), sub); return ok - 0.5*max(0, pl - 0.6), ok, pl
best = (sc(P), P); print(best[0])
while time.time() - t0 < float(sys.argv[3]):
    Q = copy.deepcopy(best[1]); s = r.uniform(3, 12)
    Q['walls'] = [[[a[0] + r.normal(0, s), a[1] + r.normal(0, s)], [b[0] + r.normal(0, s), b[1] + r.normal(0, s)]] for a, b in Q['walls']]
    Q['ln2'] = [[p[0] + r.normal(0, s), p[1] + r.normal(0, s)] for p in Q['ln2']]; Q['G'] = [Q['G'][0] + r.normal(0, s/2), Q['G'][1] + r.normal(0, s/2)]
    v = sc(Q)
    if v[0] > best[0][0]: best = (v, Q); print([round(x, 3) for x in v], flush=True); json.dump(Q, open(sys.argv[2], 'w'))
