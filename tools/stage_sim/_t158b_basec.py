# 기본 해법 후보(별 안 먹음, 3축 띠 >= 8, L <= 358) -> 출력
import json, numpy as np, t158b_g as g
o, l, _ = json.load(open('t158b_lead3.json'))[0]; T = g.tk(l, 3); ST = json.load(open('t158b_star.json'))[2]; ls = dict(l, star=tuple(ST['p']))
LL, AA, NN = [x.ravel() for x in np.meshgrid(np.arange(0, 359, 2), np.arange(0, 175, 3), np.arange(2, T + 1, 2), indexing='ij')]
z = g.go(ls, [LL, AA, NN], 3); w = (z['res'] == 1) & ~z['got']; V = np.stack([LL[w], AA[w], NN[w]], 1); BD = np.arange(-9, 10); out = []
r = np.random.default_rng(5)
for s in V[r.permutation(len(V))[:200]]:
    bb = []
    for k in range(3):
        P = np.tile(s, (19, 1)); P[:, k] = np.maximum(P[:, k] + BD, 0 if k < 2 else 1); zz = g.go(ls, list(P.T), 3); h = (zz['res'] == 1) & ~zz['got']; i = j = 9
        while i > 0 and h[i-1]: i -= 1
        while j < 18 and h[j+1]: j += 1
        bb.append(int(j - i + 1))
    if min(bb) >= 8: out.append(([int(x) for x in s], bb, round(float(s[2])/T, 2)))
out.sort(key=lambda t: -min(t[1])); [print(t) for t in out[:15]]
