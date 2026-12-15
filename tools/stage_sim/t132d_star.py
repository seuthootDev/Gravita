# 별 자리 훑기: 본 맵 2 답(▲) 격자 L2 × A × N, 별을 먹고 WIN 비율 0.15~0.35 + 띠 폭
import sys, numpy as np, sim33 as S, t132d_lay as Y
F = int(round(Y.FUEL*60)); Ls = [51, 63, 75]; As = np.arange(276, 320, 1); Ns = np.arange(1, F+1)
def runs(star):
    lay = Y.main2(Y.ANSWER); lay['star'] = star; W = []; G = []
    for L in Ls:
        AA, NN = np.meshgrid(As, Ns, indexing='ij')
        o = S.run(lay, L+AA.ravel(), L+AA.ravel()+NN.ravel(), L=L, maxf=1300)
        w = (o['res'] == 1).reshape(AA.shape); W.append(w); G.append(w & o['got'].reshape(AA.shape))
    return np.array(W), np.array(G)
def maxrun(v):
    b = 0; c = 0
    for x in v:
        c = c + 1 if x else 0; b = max(b, c)
    return b
if __name__ == '__main__':
    W0, _ = runs((-999, -999)); print('WIN', W0.sum())
    res = []
    for x in range(560, 1121, 16):
        for y in range(140, 500, 16):
            p = (float(x), float(y))
            if min(np.hypot(p[0]-q[0], p[1]-q[1]) for q in (Y.PM, Y.G, Y.JET['p'])) < 75: continue
            W, Gt = runs(p); r = Gt.sum() / max(W.sum(), 1)
            if not (0.12 <= r <= 0.4): continue
            best = (0,)
            for i in range(len(Ls)):
                for j, n in zip(*np.nonzero(Gt[i])):
                    a0 = j; a1 = j
                    while a0 > 0 and Gt[i, a0-1, n]: a0 -= 1
                    while a1 < len(As)-1 and Gt[i, a1+1, n]: a1 += 1
                    n0 = n; n1 = n
                    while n0 > 0 and Gt[i, j, n0-1]: n0 -= 1
                    while n1 < F-1 and Gt[i, j, n1+1]: n1 += 1
                    sc = min(a1-a0+1, n1-n0+1)
                    if sc > best[0]: best = (sc, Ls[i], int(As[j]), int(n+1))
            res.append((best[0], round(r, 2), p, best))
    res.sort(reverse=True)
    for r in res[:15]: print(r)
