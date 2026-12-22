# T152c 세 번째: 원본 빙결탄(turret 2) 자리·조준·위상 탐색 — 한 번 꾹 길을 끊고 이긴 칸은 지킴. python t152c_fz5.py <in.json> <seed> <secs> <out.json>
import sys, json, time, math, copy, numpy as np, t152c_g4 as G, t152c_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; r = np.random.default_rng(int(sys.argv[2])); t0 = time.time(); T = g.tk(l)
X = G.X_(l, 700); a = np.arange(0, 300, 3)
def hold(l_): return np.max([G.W(l_, [X[0], a, a*0 + m*T, a*0, a*0])[0] for m in (2, 3, 4)], 0)
w0 = G.W(l, X)[0]; h0 = hold(l); n0 = w0.sum(); print('wins', n0, 'hold L', h0.any(1).mean(), flush=True)
# 꾹 길 궤적 표본
hi = np.argwhere(h0)[:40]; HT = []
for i, j in hi: q, Tr = g.xy(l, [int(X[0][i]), int(a[j]), 3*T, 0, 0]); HT.append(Tr)
best = (-9, None)
while time.time() - t0 < float(sys.argv[3]):
    Tr = HT[r.integers(len(HT))]; k = int(r.integers(20, len(Tr) - 5)); p0 = Tr[k, :2]; d = r.uniform(120, 260); an = r.uniform(0, 360); tp = p0 + d*np.array([math.cos(math.radians(an)), math.sin(math.radians(an))])
    if not g.inb(tp, 25): continue
    l2 = copy.deepcopy(l); t = l2['turret'][2]; t['p'] = g.rd(tp); t['aim'] = round(an + 180, 2); t['reach'] = round(d + r.uniform(40, 140), 1); t['phase'] = round(int(r.integers(0, 240))/60, 4)
    if not g.ok(dict(l2, fuel=.3)): continue
    w = G.W(l2, X)[0]; h = hold(l2); keep = (w & w0).sum()/n0; s = (1 - h.any(1).mean()/max(1e-9, h0.any(1).mean()))*min(1, keep/.8)**3 * (1 + min(.3, ((w0 & ~w).sum() + (w & ~w0).sum())/n0))
    if s > best[0]: best = (s, l2); print(round(time.time() - t0), round(s, 3), 'hold', round(h.any(1).mean(), 3), 'keep', round(keep, 2), t, flush=True)
json.dump([[{}, best[1], S]], open(sys.argv[4], 'w')); print('ev', G.ev(best[1]))
