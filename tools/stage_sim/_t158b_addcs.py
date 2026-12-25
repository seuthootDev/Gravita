import sys, json, copy, numpy as np
from t158b_opt import *
import t158b_g as G0
src = json.load(open(sys.argv[1])); r = np.random.default_rng(int(sys.argv[2])); out = []
for o0, l0, _ in src[:3]:
    for t in range(12):
        l = copy.deepcopy(l0); l['_i'].setdefault('L3', 0)
        A, N = pgrid(l, 0); w = l3(l)[0]; ii, jj = np.where(w); k = int(r.integers(len(ii))); l['_i']['L3'] = int(LS[ii[k]])
        if not st_ps(r, l): continue
        if l3(l)[0].sum() < 30: continue
        if not st_cs(r, l): continue
        o = score(l)
        print(t, round(o['s'], 4), {k_: o.get(k_) for k_ in KEYS}, flush=True)
        out.append([o, l, []])
out.sort(key=lambda x: -x[0]['s']); json.dump(out, open(f't158b_c_{sys.argv[2]}.json', 'w')); print(G0.FAIL)
