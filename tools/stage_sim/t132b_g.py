# Goal 칸 지도: 정적 배치(레이저·소행성 없이) L × N1 × d2 × N2 궤적이 지나는 칸
import sys, time, numpy as np, sim33, t132b_lay as T
l = T.lay()
PER = 2*int(round(T.GEO['flip']*60)); CS = 20; NX, NY = 1440//CS, 756//CS
Ls = range(0, PER, 6); N1s = range(0, 44, 4); D2s = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else [160, 200, 240]; N2s = range(0, 92, 4)
P = np.array([(L, n1, d2, n2) for L in Ls for n1 in N1s for d2 in D2s for n2 in N2s])
H = np.zeros((NY, NX, len(P)), bool); t0 = time.time()
for L in Ls:
    m = np.where(P[:, 0] == L)[0]; q = P[m]
    A = L + 10; r = sim33.run(l, np.full(len(q), A), A + q[:, 1], A2=L + q[:, 2], B2=L + q[:, 2] + q[:, 3], L=L, maxf=1300, trace=True)
    X = np.array([t[0] for t in r['tr']]); Y = np.array([t[1] for t in r['tr']])
    for j, i in enumerate(m):
        k = min(r['fr'][j] - L, len(X))
        cx = np.clip((X[:k, j] // CS).astype(int), 0, NX - 1); cy = np.clip((Y[:k, j] // CS).astype(int), 0, NY - 1)
        ok = (X[:k, j] >= 0) & (X[:k, j] < 1440) & (Y[:k, j] >= 0) & (Y[:k, j] < 756)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                H[np.clip(cy[ok] + dy, 0, NY - 1), np.clip(cx[ok] + dx, 0, NX - 1), i] = True
np.savez_compressed('_t132b_H.npz', H=H, P=P)
print('done', time.time() - t0)
