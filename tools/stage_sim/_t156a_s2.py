import sys, json, copy, numpy as np, t156a_g as g
P = json.load(open(sys.argv[1])); o, l, S = P[int(sys.argv[2])]; l.pop('_info', None); S = o.get('sol', S)
print('G', l['G'], 'fuel', l['fuel'], 'vmax', l['vmax'], 'v0', l['v0'], S)
def ev(l):
    X = g.samples(l, S, 4800); w = g.res(l, X) == 1; m = max(1, int(w.sum()))
    r_ = np.random.default_rng(3); I = lambda a, b: r_.integers(a, b, 320); t = int(round(l['fuel']*60)); Y = [np.arange(4, 240, 8), I(0, 200), I(3, t + 1), I(0, 300), I(3, t + 1)]; m_ = max(20, int((g.res(l, Y) == 1).sum()))
    d = [round(float((g.res(l, g.z(Y, i)) == 1).sum()/m_), 2) for i in (2, 4)]
    return round(float(w.any(1).mean()), 3), round(m/4800/max(w.any(1).mean(), 1e-9), 3), m_, d, g.idle(l)
print('base', ev(l))
for f in (.3, .35, .4, .45):
    l2 = copy.deepcopy(l); l2['fuel'] = f; print('fuel', f, ev(l2))
for vm in (300, 330, 360, 400, 440):
    l2 = copy.deepcopy(l); l2['vmax'] = float(vm); print('vmax', vm, ev(l2))
