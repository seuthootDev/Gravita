import sys, numpy as np, sim33, t132b_lay as T, t132b_rs as R
def run(c, flip):
    l = T.lay(**c); PER = 2*int(round(c['geo']['flip']*60))
    Ls = range(0, PER, 4); N1s = range(0, 30, 3); N2s = range(0, 76, 4); D2s = list(range(60, 241, 30))
    H, P = R.cells(l, PER, Ls, N1s, D2s, N2s)
    out = []
    bh = c['bh']; big = c['big']['p'] if c.get('big') else None
    for cy in range(H.shape[0]):
        for cx in range(H.shape[1]):
            w = H[cy, cx]
            if w.sum() < 4: continue
            x, y = cx*20+10, cy*20+10
            if x < 700 or np.hypot(x-bh[0], y-bh[1]) < 110 or (big and np.hypot(x-big[0], y-big[1]) < 110): continue
            Q = P[w]
            if (Q[:, 3] == 0).any() or Q[:, 3].max() >= 68: continue
            lf = len(set(Q[:, 0])) / len(Ls)
            n1f = np.mean([len(set(Q[Q[:, 0] == L, 1])) for L in set(Q[:, 0])]) / len(N1s)
            single = int((Q[:, 1] == 0).sum())
            out.append((round(lf, 2), round(float(n1f), 2), int(Q[:, 3].min()), int(Q[:, 3].max()), int(w.sum()), single, x, y))
    out.sort(key=lambda t: -t[4])
    return out
if __name__ == '__main__':
    c = dict(geo=dict(p=(439.3, 249.7), r=62.98, flip=0.8, phase=0.0), bh=(782.5, 360.4), big=dict(p=(1286.1, 464.4), cls=2))
    for t in run(c, 0.8)[:25]: print(t)
