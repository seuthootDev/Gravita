import sys, json, copy, time, numpy as np, t156a_g as g
o, l, S = json.load(open('t156a_p_32.json'))[0]; l.pop('_info', None)
def lw(l, n=4800):
    X = g.samples(l, S, n); w = g.res(l, X) == 1; return round(float(w.any(1).mean()), 3), int(w.sum())
t = time.time(); print('base', lw(l), round(time.time()-t, 1))
pu = np.array(l['pulsar'][0]['p']); T = g.xy(l, S)[1]; k = g.near(T, pu); c = T[k, :2]; d = (pu - c)/np.linalg.norm(pu - c)
print('pulsar dist', np.linalg.norm(pu-c))
for dd in (20, 40, 60, 80):
    l2 = copy.deepcopy(l); l2['pulsar'][0]['p'] = g.rd(pu + dd*d); print('pu+', dd, lw(l2))
for dx in (-60, -30, 30, 60, 100):
    l2 = copy.deepcopy(l); l2['cs']['x'] += dx; print('cs x', dx, g.ok(l2), lw(l2))
for tl in (-20, -5, 5, 20):
    l2 = copy.deepcopy(l); l2['cs']['tilt'] = tl; print('tilt', tl, lw(l2))
l2 = g.off(l, 'cs'); print('comet off', lw(l2))
