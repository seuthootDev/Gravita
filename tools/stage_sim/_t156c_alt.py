# 별 (1287,423)을 안 먹는 다른 기본 해법: 연료 <= .9 · 캡슐 필요 · 띠 >= 6
import json, time, numpy as np, t156c_g as G, t152c_g as g
o, l, S = json.load(open('t156c_c.json'))[0]; SP = (1287.0, 423.0); t0 = time.time()
X = G.X_(l, m=3000); w, _ = G.Wn(l, X); V = g.wins(X, w); t = g.tk(l)
#V = V[(V[:, 0] <= 300)]
# N2를 연료 .9 안으로 줄인 변형도 봄
C = []
for v in V:
    v = v.tolist(); n2max = int(.9*1.25*t) - v[2]
    if n2max < 1: continue
    if v[4] > n2max: v[4] = n2max
    C.append(v)
C = np.unique(np.array(C), axis=0); print('cands', len(C), flush=True)
ls = dict(l, star=SP); q = G.go(ls, list(C.T)); ok = (q['res'] == 1) & ~q['got']; C = C[ok]
nc = G.go(g.rm(l, ('turret', G.TK)), list(C.T))['res'] != 1; C = C[nc]; print('win, nostar, needs capsule', len(C), flush=True)
best = []
for v in C[np.random.default_rng(0).permutation(len(C))]:
    if time.time() - t0 > 250: break
    b = g.bands(l, v.tolist()); best.append((min(b), b, v.tolist()))
    if min(b) >= 6: print('OK', b, v.tolist(), round(G.fuel_use(l, v), 2), flush=True)
best.sort(key=lambda z: -z[0]); print(best[:5])
