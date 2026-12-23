# T152h 셋째 바퀴 (INBOX 2026-12-23 20:05 (A)): 후보 하나에서 이긴 입력 전부의 띠·캡슐 없이(nd2)를 재어 가장 튼튼한 해법을 찾음.
# python t152h_a.py <in.json> <idx> [step]  → 띠 min 높은 순 10개 (bands = [L, a1, N1, g, N2], nd2 = 급유선 없이 이김 1)
import sys, json, numpy as np, t152h_g as h, t152c_g as g
f, i = sys.argv[1], int(sys.argv[2]); st = int(sys.argv[3]) if len(sys.argv) > 3 else 12
o, l, S = json.load(open(f))[i]
X = h.X_(l, step=st); w, q = h.Wn(l, X); V = g.wins(X, w); print('wins', len(V), 'Lw', round(float(w.any(1).mean()), 3))
B = [g.bands(l, v.tolist()) for v in V]; sc = [min(b[:4] + [b[4] + 4]) for b in B]
nt = h.go(g.rm(l, ('turret', 0)), V.T)['res'] == 1
for k in np.argsort(sc)[::-1][:12]: print(V[k].tolist(), B[k], 'nd2', int(nt[k]))
print('min>=6:', sum(s >= 6 for s in sc), ' min>=6 & capsule needed:', sum(s >= 6 and not n for s, n in zip(sc, nt)))
