import sys, json, copy, numpy as np, t156d_g as g
C = json.load(open(sys.argv[1])); o, l, S = C[int(sys.argv[2]) if len(sys.argv) > 2 else 0]
print('S', S, 'G', l['G'], 'planets', [(p.get('ab'), p['cls'], p['p']) for p in l['planets']])
cnt = lambda l_, m, c=1: int((g.grid(l_, m)[3] == c).sum())
for nm, i in (('lava', g.LV), ('planetS', g.PS)):
    l2 = copy.deepcopy(l); l2['planets'].pop(i)
    print(nm, 'removed: ans', cnt(l2, 2), 'noans', cnt(l2, 0), 'origC', cnt(g.worig(l2), 2), 'idle', g.idle(l2, 2))
print('base ans', cnt(l, 2), 'noans', cnt(l, 0), 'origC', cnt(g.worig(l), 2), 'core', cnt(l, 1, 17))
l3 = copy.deepcopy(l); l3['turret'] = []; print('no deploy ans', cnt(l3, 2))
l4 = copy.deepcopy(l); l4['planets'][g.BL]['ab'] = None; l4['planets'][g.BL].pop('dir'); l4['planets'][g.BL].pop('strong'); print('blue off ans', cnt(l4, 2))
Ls, a, n, R1 = g.grid(l, 1); c = R1 == 17; i, j = np.where(c); V = np.stack([Ls[i], a[j], n[j], 0*i, 0*i], 1)
bb = max((min(b), b, v.tolist()) for v in V[np.random.default_rng(1).permutation(len(V))[:40]] for b in [g.bands(l, v.tolist(), 1, 17)])
print('map1 core best bands', bb, 'Lc', round(float(c.any(1).mean()), 3), 'O_', l['O_'], 'tf', l['tf'], 'ring', l.get('ring'), 'fuel', l['fuel'], 'vmax', l['vmax'])
print('map2 bands', g.bands(l, S), 'sol', S)
