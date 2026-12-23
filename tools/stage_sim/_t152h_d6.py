import json, numpy as np, t152h_g as h, t152c_g as g, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]; D = json.load(open('_t152h_d5.json'))
sol = lambda c: [1956, c[0], c[1], c[2] - c[0] - c[1], 40]
seen = set()
for gr, sw, p, s, b, wr in D:
    l2 = dict(l, star=tuple(p)); S1, S0 = sol(s), sol(b)
    q = F.run(l2, *[[S1[i], S0[i]] for i in range(5)], maxf=1000)
    sb = g.bands(l2, S1, got=True); bb = g.bands(l2, S0)
    print(sw, p, 'star', S1, q['res'][0], bool(q['got'][0]), sb, '| base', S0, q['res'][1], bool(q['got'][1]), bb, flush=True)
