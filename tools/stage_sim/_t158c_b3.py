# 층 m 후보 둘레 1f 격자: L(±16) x A(±16) x N(±16) 이긴 수와 세 축 띠
import sys, json, numpy as np, t158c_g as g
l = json.load(open(sys.argv[1]))[0]; m = int(sys.argv[2]); c = [int(x) for x in sys.argv[3:6]]; t = g.tk(l, m)
def band(s):
    P = []
    for ax in range(3):
        for d in range(-15, 16):
            u = list(s); u[ax] = max(u[ax] + d, 0 if ax < 2 else 1); P.append(u)
    P = np.array(P); P[:, 2] = np.minimum(P[:, 2], t); w = (g.go(l, [P[:, 0], P[:, 1], P[:, 2]], m, 1100)['res'] == g.TGT[m]).reshape(3, 31); r = []
    for h in w:
        if not h[15]: r.append(0); continue
        i = j = 15
        while i > 0 and h[i-1]: i -= 1
        while j < 30 and h[j+1]: j += 1
        r.append(j - i + 1)
    return r
best = []
for L in range(c[0]-16, c[0]+17, 4):
    for A in range(c[1]-16, c[1]+17, 4):
        for N in range(max(1, c[2]-16), min(t, c[2]+16)+1, 4):
            b = band((L, A, N)); best.append((min(b), L, A, N, b))
best.sort(key=lambda z: (-z[0], z[3])); [print(z) for z in best[:8]]
