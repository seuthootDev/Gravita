# T158c 셋째 바퀴: 층별 기본 해법 고르기(L < 360 — C22 출발 대기) — 고운 격자에서 경계에서 가장 먼 칸 -> 1f 띠(±12, 세 축).
# python t158c_sol.py <in.json> <idx> [nmax1] -> 층 1·2·3 후보(띠 순)
import sys, json, numpy as np, t158c_g as g
l = json.load(open(sys.argv[1]))[int(sys.argv[2])]; NMAX = int(sys.argv[3]) if len(sys.argv) > 3 else 99; TG = g.TGT
def cand(m, Am):
    t = g.tk(l, m); Ls = np.arange(0, 360, 3); As = np.arange(0, Am, 3); Ns = np.arange(2, min(t, NMAX) + 1, 2)
    LL, AA, NN = [x.ravel() for x in np.meshgrid(Ls, As, Ns, indexing='ij')]
    W = (g.go(l, [LL, AA, NN], m, 1100)['res'] == TG[m]).reshape(len(Ls), len(As), len(Ns)); out = []
    for i, j, k in zip(*np.where(W)):
        d = 0
        while d < 6 and all(0 <= i+a < W.shape[0] and 0 <= j+b < W.shape[1] and 0 <= k+c < W.shape[2] and W[i+a, j+b, k+c] for a in (-d-1, 0, d+1) for b in (-d-1, 0, d+1) for c in (-d-1, 0, d+1)): d += 1
        out.append((d, int(Ls[i]), int(As[j]), int(Ns[k])))
    out.sort(key=lambda z: (-z[0], z[3])); return out, int(W.sum())
def bands(m, s):
    P = []
    for ax in range(3):
        for d in range(-12, 13):
            u = list(s); u[ax] = max(u[ax] + d, 0 if ax < 2 else 1); P.append(u)
    P = np.array(P); w = (g.go(l, [P[:, 0], P[:, 1], P[:, 2]], m, 1100)['res'] == TG[m]).reshape(3, 25); r = []
    for h in w:
        i = j = 12
        if not h[12]: r.append(0); continue
        while i > 0 and h[i-1]: i -= 1
        while j < 24 and h[j+1]: j += 1
        r.append(j - i + 1)
    return r
for m, Am in ((1, 216), (2, 216), (3, l['_i']['Am'])):
    c, n = cand(m, Am); print('layer', m, 'wins', n, 'tank', g.tk(l, m), flush=True)
    for z in c[:6]: print('  ', z, 'bands', bands(m, z[1:]), flush=True)
