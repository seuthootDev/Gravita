# 무작위 배치 + 띠 폭 점수: (L,N1,d2)마다 이기는 N2 연속 폭 ≥ 6f 인 묶음 수
import sys, time, numpy as np, sim33, t132b_lay as T, t132b_rs as R
NS = 2
def score(H, P, c, nL, nN1):
    bh = c['bh']; big = c['big']['p'] if c.get('big') else None
    keys = P[:, :3]; best = []
    for cy in range(H.shape[0]):
        for cx in range(H.shape[1]):
            w = H[cy, cx]
            if w.sum() < 6: continue
            x, y = cx*20+10, cy*20+10
            if x > 1400 or y < 40 or y > 716 or x < 760 or np.hypot(x-bh[0], y-bh[1]) < 120 or (big and np.hypot(x-big[0], y-big[1]) < 110): continue
            Q = P[w]
            if (Q[:, 3] == 0).any() or Q[:, 3].max() >= 66: continue
            if (Q[:, 1] == 0).sum() > 0.1*len(Q): continue
            lf = len(set(Q[:, 0])) / nL
            if not (0.3 <= lf <= 0.8): continue
            g = {}
            for q in Q: g.setdefault((q[0], q[1], q[2]), []).append(q[3])
            wide = 0
            for v in g.values():
                v = sorted(v); run = 1; mx = 1
                for a, b in zip(v, v[1:]):
                    run = run + 1 if b - a == NS else 1; mx = max(mx, run)
                if mx*NS >= 6: wide += 1
            n1f = np.mean([len(set(Q[Q[:, 0] == L, 1])) for L in set(Q[:, 0])]) / nN1
            if n1f > 0.6: continue
            best.append((wide, round(len(g) and wide/len(g), 2), round(lf, 2), round(float(n1f), 2), int(Q[:, 3].min()), int(Q[:, 3].max()), x, y))
    best.sort(key=lambda t: -t[0])
    return best
def evalc(c):
    l = T.lay(**c); PER = 2*int(round(c['geo']['flip']*60))
    Ls = range(0, PER, max(1, PER//14)); N1s = range(0, 25, 3); N2s = range(0, 75, NS); D2s = list(range(60, 181, 30))
    H, P = R.cells(l, PER, Ls, N1s, D2s, N2s)
    return score(H, P, c, len(Ls), len(N1s))
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); t0 = time.time()
    while time.time() - t0 < float(sys.argv[2]):
        geo = dict(p=(float(rng.uniform(380, 560)), float(rng.uniform(140, 300))), r=float(rng.uniform(55, 95)), flip=round(float(rng.uniform(0.7, 1.1)), 2), phase=0.0)
        bh = (float(rng.uniform(650, 1000)), float(rng.uniform(250, 600)))
        big = dict(p=(float(rng.uniform(950, 1320)), float(rng.uniform(150, 620))), cls=2)
        if np.hypot(big['p'][0]-bh[0], big['p'][1]-bh[1]) < 280: continue
        c = dict(geo=geo, bh=bh, big=big)
        o = evalc(c)
        if o and o[0][0] >= 4:
            print(o[0][0], o[:2], 'C', repr({'geo': dict(p=tuple(round(v, 1) for v in geo['p']), r=round(geo['r'], 1), flip=geo['flip'], phase=0.0), 'bh': tuple(round(v, 1) for v in bh), 'big': dict(p=tuple(round(v, 1) for v in big['p']), cls=2)}), flush=True)
