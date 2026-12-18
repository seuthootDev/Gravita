# T142b 별 자리 후보마다 별 해법 견고성(띠 최솟값)·별/WIN. python t142b_starrob.py x,y x,y ...
import sys, os, json, numpy as np, t142b_g as S, t142b_rob as R
from scipy.ndimage import uniform_filter
l0 = json.load(open('t142b_final.json')); st = (6, 8, 3, 12, 3)
for a in sys.argv[1:]:
    l = dict(l0, star=[float(x) for x in a.split(',')])
    ax, o = S.lattice(l, st); W = o['res'] == 1; g = W & o['got']
    ratio = g.sum()/max(W.sum(), 1); idx = np.argwhere(g); dens = uniform_filter(g.astype(float), size=3); best = None
    for i in np.argsort(-dens[tuple(idx.T)])[:int(os.environ.get('K', 80))]:
        c = np.array([ax[k][idx[i][k]] for k in range(5)])
        def band_star(c):
            w = []
            for k in range(5):
                P = np.repeat(c[None], len(R.D), 0); P[:, k] += R.D; ok = (P >= 0).all(1)
                if k == 0: P[:, 0] %= S.PER
                Pn = np.asarray(P); L = Pn[:, 0]; A = L + Pn[:, 1]; B = A + Pn[:, 2]; A2 = B + Pn[:, 3]; B2 = A2 + Pn[:, 4]
                win = np.zeros(len(P), bool)
                for Lv in np.unique(L):
                    m = L == Lv; q = S.sim36.run(l, A[m], B[m], A2=A2[m], B2=B2[m], L=int(Lv), maxf=int(Lv) + 1500); win[m] = (q['res'] == 1) & q['got']
                win &= ok; j = 8
                if not win[j]: return w + [0]*(5 - k)
                a_ = b_ = j
                while a_ > 0 and win[a_ - 1]: a_ -= 1
                while b_ < len(win) - 1 and win[b_ + 1]: b_ += 1
                w.append(b_ - a_ + 1)
                if w[-1] < 5: return w + [0]*(4 - k)
            return w
        w = band_star(c)
        if best is None or (min(w), sum(w)) > (min(best[1]), sum(best[1])): best = (c.tolist(), w)
    print(a, 'ratio', round(float(ratio), 3), 'best', best, flush=True)
