# T152d 두 번째 시도: 극저온 하나(turret j)를 우회로(답 없이 Goal·본 맵 1 Goal) 막기 자리로 — 133 t152c_fz5 방식.
# python t152d_fz.py <in.json> <j> <seed> <secs> <out.json>
import sys, json, time, math, copy, numpy as np, t152d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; j = int(sys.argv[2]); r = np.random.default_rng(int(sys.argv[3])); t0 = time.time()
Ls = np.arange(0, g.PER, 6)
def hgrid(l_, mode, fu, Lx=Ls):
    a, n = [x.ravel() for x in np.meshgrid(np.arange(0, 151, 6), np.arange(2, int(round(fu*60)) + 1, 3))]
    return g.go(l_, g.fl_((Lx, a, n, a*0, a*0)), mode)['res'], a, n
X = g.samples(l, S, 4800)
def W(l_): return g.res(l_, X) == 1
def byp(l_): return sum(int((hgrid(l_, m, f)[0] == 1).sum()) for m, f in ((0, l_['fuel']), (1, l_['tf'])))
w0 = W(l); n0 = w0.sum(); b0 = byp(l); print('wins', n0, 'win L', round(w0.any(1).mean(), 3), 'bypass', b0, round(time.time() - t0), flush=True)
HT = []
for m, f in ((0, l['fuel']), (1, l['tf'])):
    rs, a, n = hgrid(l, m, f); rs = rs.reshape(len(Ls), -1); hi = np.argwhere(rs == 1); r.shuffle(hi)
    for i, k in hi[:25]: HT.append((m, g.xy(dict(l, fuel=f) if m == 0 else l, [int(Ls[i]), int(a[k]), int(n[k]), 0, 0], m)[1]))
print('traces', len(HT), round(time.time() - t0), flush=True)
best = (-9, None, None)
while time.time() - t0 < float(sys.argv[4]) and HT:
    m, Tr = HT[r.integers(len(HT))]; k = int(r.integers(max(10, len(Tr)//3), len(Tr) - 3)); p0 = Tr[k, :2]; d = r.uniform(120, 300); an = r.uniform(0, 360); tp = p0 + d*g.u(an)
    if not g.inb(tp, 30): continue
    l2 = copy.deepcopy(l); t = l2['turret'][j]; t['p'] = g.rd(tp); t['aim'] = round(an + 180, 2); t['reach'] = round(d + r.uniform(40, 140), 1); t['phase'] = round(int(r.integers(0, 240))/60, 4)
    if not g.ok(l2): continue
    w = W(l2); keep = (w & w0).sum()/n0; wl = w.any(1).mean()
    if keep < .6 or wl < .14: continue
    b = byp(l2); s = (1 - b/max(1, b0))*min(1, keep/.8)**2*min(1, wl/.17)
    if s > best[0]: best = (s, l2, dict(byp=b, keep=round(keep, 2), wl=round(wl, 3))); print(round(time.time() - t0), round(s, 3), best[2], t, flush=True)
json.dump([[best[2] or {}, best[1] or l, S]], open(sys.argv[5], 'w')); print('done', best[0], best[2])
