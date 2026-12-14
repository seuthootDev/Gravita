# 무작위 배치 탐색: 폭풍·블랙홀·큰 행성 자리 → 좋은 Goal 칸 수
import sys, time, numpy as np, sim33, t132b_lay as T
CS = 20; NX, NY = 1440//CS, 756//CS
def cells(l, PER, Ls, N1s, D2s, N2s):
    P = np.array([(L, n1, d2, n2) for L in Ls for n1 in N1s for d2 in D2s for n2 in N2s])
    H = np.zeros((NY, NX, len(P)), bool)
    for L in Ls:
        m = np.where(P[:, 0] == L)[0]; q = P[m]
        r = sim33.run(l, np.full(len(q), L+10), L+10+q[:, 1], A2=L+q[:, 2], B2=L+q[:, 2]+q[:, 3], L=L, maxf=1100, trace=True)
        X = np.array([t[0] for t in r['tr']]); Y = np.array([t[1] for t in r['tr']])
        for j, i in enumerate(m):
            k = min(r['fr'][j] - L, len(X))
            x = X[:k, j]; y = Y[:k, j]; ok = (x >= 0) & (x < 1440) & (y >= 0) & (y < 756)
            cx = (x[ok] // CS).astype(int); cy = (y[ok] // CS).astype(int)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    H[np.clip(cy + dy, 0, NY-1), np.clip(cx + dx, 0, NX-1), i] = True
    return H, P
def score(H, P, l, nL, nN1):
    out = []
    bh = l['bh'][0] if l.get('bh') else None; big = l['planets'][0]['p'] if l['planets'] else None
    for cy in range(NY):
        for cx in range(NX):
            w = H[cy, cx]
            if w.sum() < 4: continue
            x, y = cx*CS+10, cy*CS+10
            if x < 700: continue
            if bh and np.hypot(x-bh[0], y-bh[1]) < 110: continue
            if big and np.hypot(x-big[0], y-big[1]) < 110: continue
            Q = P[w]
            if (Q[:, 3] == 0).any(): continue
            lf = len(set(Q[:, 0])) / nL
            if not (0.25 <= lf <= 0.75): continue
            if Q[:, 3].max() >= P[:, 3].max() - 6 or Q[:, 3].min() < 8: continue
            n1f = np.mean([len(set(Q[Q[:, 0] == L, 1])) for L in set(Q[:, 0])]) / nN1
            if n1f > 0.6: continue
            out.append((round(lf, 2), round(float(n1f), 2), int(Q[:, 3].min()), int(Q[:, 3].max()), int(w.sum()), x, y))
    return out
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); t0 = time.time()
    while time.time() - t0 < float(sys.argv[2]):
        geo = dict(p=(float(rng.uniform(380, 560)), float(rng.uniform(140, 280))), r=float(rng.uniform(55, 100)), flip=round(float(rng.uniform(1.0, 2.0)), 2), phase=0.0)
        bh = (float(rng.uniform(620, 1050)), float(rng.uniform(250, 650)))
        big = dict(p=(float(rng.uniform(900, 1300)), float(rng.uniform(150, 620))), cls=2) if rng.random() < 0.7 else None
        if big and np.hypot(big['p'][0]-bh[0], big['p'][1]-bh[1]) < 300: big = None
        l = T.lay(geo=geo, bh=bh, big=big)
        PER = 2*int(round(geo['flip']*60))
        Ls = range(0, PER, max(1, PER//20)); N1s = range(0, 42, 6); N2s = range(0, 96, 6)
        H, P = cells(l, PER, Ls, N1s, [180, 240], N2s)
        o = score(H, P, l, len(Ls), len(N1s))
        if o:
            o.sort(key=lambda t: -t[4])
            print(len(o), o[:3], 'geo', {k: (tuple(round(v, 1) for v in geo[k]) if k == 'p' else round(geo[k], 2)) for k in geo}, 'bh', tuple(round(v, 1) for v in bh), 'big', big and tuple(round(v, 1) for v in big['p']), flush=True)
