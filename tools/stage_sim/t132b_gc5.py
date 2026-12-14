import sys, time, numpy as np, sim33, t132b_lay as T
CS = 20; NX, NY = 72, 38
N1s = list(range(0, 25, 4)); D2s = list(range(60, 241, 30)); N2s = list(range(0, 75, 2))
nA, nB, nC = len(N1s), len(D2s), len(N2s)
l = T.lay(margin=0.0)
acc_b = np.zeros((NY, NX)); acc_u = np.zeros((NY, NX)); acc_L = np.zeros((NY, NX)); acc_sw = np.zeros((NY, NX)); t0 = time.time()
Ls = range(0, 3120, int(sys.argv[1]) if len(sys.argv) > 1 else 26)
for L in Ls:
    P = np.array([(n1, d2, n2) for n1 in N1s for d2 in D2s for n2 in N2s])
    r = sim33.run(l, L+10+0*P[:, 0], L+10+P[:, 0], A2=L+P[:, 1], B2=L+P[:, 1]+P[:, 2], L=L, maxf=L+1000, trace=True)
    X = np.array([t[0] for t in r['tr']]); Y = np.array([t[1] for t in r['tr']])
    H = np.zeros((NY, NX, len(P)), bool)
    for j in range(len(P)):
        k = min(r['fr'][j] - L, len(X)); x = X[:k, j]; y = Y[:k, j]; ok = (x >= 0) & (x < 1440) & (y >= 0) & (y < 756)
        cx = (x[ok] // CS).astype(int); cy = (y[ok] // CS).astype(int)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1): H[np.clip(cy+dy, 0, NY-1), np.clip(cx+dx, 0, NX-1), j] = True
    # 이긴 판의 연료 = 그 칸에 닿는 순간까지가 아니라 끝까지 → 근사: N1+N2 >= 연료 프레임이면 empty
    empty = (P[:, 0] + np.minimum(P[:, 2], 999)) >= int(T.FUEL*60) - 1
    Hr = H.reshape(NY, NX, nA, nB, nC); E = empty.reshape(nA, nB, nC)
    anyw = Hr.any(-1)
    une = (Hr & E).any(-1)
    run = np.zeros(Hr.shape[:-1]); cur = np.zeros(Hr.shape[:-1])
    for c in range(nC):
        cur = np.where(Hr[..., c], cur + 1, 0); run = np.maximum(run, cur)
    z = Hr[..., 0]
    bnd = anyw & ~une & ~z & (run*2 >= 6)
    acc_b += bnd.sum((-1, -2)); acc_u += (une | z).sum((-1, -2)); acc_L += anyw.any((-1, -2)); acc_sw += (Hr[..., 0, :, :]).any(-1).sum(-1)
np.savez('_t132b_gc5.npz', b=acc_b, u=acc_u, L=acc_L, sw=acc_sw)
out = []
for cy in range(2, NY-2):
    for cx in range(40, NX-2):
        x, y = cx*CS+10, cy*CS+10
        if np.hypot(x-T.BIG['p'][0], y-T.BIG['p'][1]) < 110 or np.hypot(x-T.BH[0], y-T.BH[1]) < 120: continue
        b = acc_b[cy, cx]; u = acc_u[cy, cx]
        if b >= 10: out.append((int(b), int(u), round(u/(b+u), 2), int(acc_L[cy, cx]), int(acc_sw[cy, cx]), x, y))
out.sort(key=lambda t: (t[2], -t[0]))
for o in out[:30]: print(o)
print('time', time.time()-t0, 'nL', len(Ls))
