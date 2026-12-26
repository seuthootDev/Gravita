import json, sys, math, numpy as np, collections, t158c_g as g
l = json.load(open(sys.argv[1]))[int(sys.argv[2]) if len(sys.argv) > 2 else 0]
r = np.random.default_rng(0); q0 = g.sweep2(l, None, 700, True); print('noHU codes', collections.Counter(q0['res'].tolist()))
pm = l['planets'][g.PM]['p']; T = g.path(l, 2); d = np.hypot(T[:, 0]-pm[0], T[:, 1]-pm[1]); print('idle path min dist to M', round(d.min()), 'at f', int(d.argmin()), 'len', len(T))
for _ in range(12):
    rr = float(r.uniform(28, 45)); Ro = float(r.uniform(140, 230)); P = int(r.choice([240, 300, 360, 450, 600])); sg = r.choice([-1, 1])
    hu = dict(p=pm, r=rr, strong=True, spin=int(r.choice([-1, 1])), orbit=(pm[0], pm[1], Ro, sg*2*math.pi*60/P, float(r.uniform(0, 6.28))))
    q = g.sweep2(dict(l, HU=hu), 'ans', 700, True)
    ch = (q['res'] != q0['res']) | (np.abs(np.where(q['res'] > 0, q['fr'], 0) - np.where(q0['res'] > 0, q0['fr'], 0)) > 3)
    print(round(Ro), P, round(ch.mean(), 2), dict(collections.Counter(q['res'].tolist())))
