# T156d 바탕 마무리: g.finish(용암 → Goal → 막는 행성 S → 거친 격자 나쁜 모드) + score. python t156d_finish.py <out.json> <seed> <base.json ...>
import sys, json, copy, numpy as np, t156d_g as g
r = np.random.default_rng(int(sys.argv[2])); out = []
for fn in sys.argv[3:]:
    for i, b in enumerate(json.load(open(fn))):
        x = g.finish(r, copy.deepcopy(b['l']), b['S'], b['k'][2], 8)
        if x:
            l, S = x; o = g.score(l); out.append((o, l, o.get('sol', S))); print(fn, i, round(o['s'], 4), {k: o.get(k) for k in ('n', 'Lw', 'g0', 'g1', 'gw', 'Lc', 'i2', 'i1', 'ch', 'band', 'fuel')}, flush=True)
out.sort(key=lambda o: -o[0]['s']); json.dump(out, open(sys.argv[1], 'w')); print(g.FAIL)
