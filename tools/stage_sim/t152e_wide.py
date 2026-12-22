# T152e Stage 135 퍼즐 넓은 표본 검사: L 0..719 4f 걸음 × 넓은 조작 M개(a1 0..150, N1 2..탱크, g 0..220, N2 0..남은 탱크).
# 창(이긴 L 비율) · 이긴 칸 · 극저온 맞은 비율 · 밀기 1/2 빼면 남는 L · 방치 · 끔 비교. python t152e_wide.py <json> [i] [M]
import sys, json, time, numpy as np, t152e_g as g
P = json.load(open(sys.argv[1])); i = int(sys.argv[2]) if len(sys.argv) > 2 else 0; M = int(sys.argv[3]) if len(sys.argv) > 3 else 1000; o, l, S = P[i]; t0 = time.time()
r = np.random.default_rng(3); t = int(round(l['fuel']*60)); n1 = r.integers(2, t + 1, M)
X = [np.arange(0, 720, 4), r.integers(0, 151, M), n1, r.integers(0, 221, M), np.maximum(0, (r.random(M)*(t - n1 + 1)).astype(int))]
q = g.go(l, g.fl_(X)); w = (q['res'] == 1).reshape(len(X[0]), -1); A = w.any(1); fz = q['frz_n'].reshape(w.shape)[w] > 0
def lw(X_, l_=l): w2 = g.res(l_, X_) == 1; return w2
o = dict(win=round(float(A.mean()), 3), n=int(w.sum()), fz=round(float(fz.mean()), 3), idle=g.idle(l, 2))
for nm, k in ((1, 2), (2, 4)):
    w2 = lw(g.z(X, k)); o[f'drop{nm}'] = round(float((w2.any(1) & A).sum()/max(1, A.sum())), 3)
for nm, k in g.CH:
    w2 = lw(X, g.off(l, k)); o[nm] = (round(float((w & ~w2).sum()/w.sum()), 2), round(float((w2 & ~w).sum()/w.sum()), 2), round(float(w2.any(1).mean()), 3))
w2 = lw(X, dict(l, turret=l['turret'][:2])); o['no_cr'] = (round(float((w & ~w2).sum()/w.sum()), 2), round(float((w2 & ~w).sum()/w.sum()), 2), round(float(w2.any(1).mean()), 3))
print(sys.argv[1], i, o, 'S', S, 'secs', round(time.time() - t0))
