# T142b 견고성: 좋은 칸(반사판 튕김 + 웜홀) 중 밀도 높은 K개의 띠(L·A1·N1·G·N2 각 ±8, 연속 WIN)와 고리 안 통과 여부.
import os, numpy as np, sim36, t142b_g as S
from scipy.ndimage import uniform_filter
D = np.arange(-8, 9)
def runs(l, P):
    P = np.asarray(P); L = P[:, 0]; A = L + P[:, 1]; B = A + P[:, 2]; A2 = B + P[:, 3]; B2 = A2 + P[:, 4]
    out = np.zeros(len(P), np.int8); fu = np.zeros(len(P))
    for Lv in np.unique(L):
        m = L == Lv; q = sim36.run(l, A[m], B[m], A2=A2[m], B2=B2[m], L=int(Lv), maxf=int(Lv) + 1500)
        out[m] = q['res']; fu[m] = q['fuel']
    return out, fu
def band(l, c):
    w = []
    for k in range(5):
        P = np.repeat(c[None], len(D), 0); P[:, k] += D; ok = (P >= 0).all(1)
        if k == 0: P[:, 0] %= S.PER
        r_, fu = runs(l, P); win = (r_ == 1) & ok
        if k in (2, 4):
            for j in range(9, len(D)):
                if fu[j - 1] <= 1e-9: win[j:] = False; break
        a = b = 8
        if not win[8]: w.append(0); continue
        while a > 0 and win[a - 1]: a -= 1
        while b < len(D) - 1 and win[b + 1]: b += 1
        w.append(b - a + 1)
        if w[-1] < 3: return w + [0]*(4 - k)
    return w
def inside_ring(l, c):
    L, A1, N1, G, N2 = map(int, c); a = L + A1; b = a + N1
    q = sim36.run(l, [a], [b], A2=[b + G], B2=[b + G + N2], L=L, maxf=L + 1500, trace=True)
    xy = np.array([[t[0][0], t[1][0]] for t in q['tr']]); return float(np.hypot(*(xy - np.array(l['smbh'][0]['p'])).T).min())
def robust_best(l, K=150, st=(6, 6, 3, 12, 3)):
    os.environ['NEEDBO'] = '1'
    ax, o = S.lattice(l, st); W = o['res'] == 1; good = S.goodmask(o, W) & ~W[..., :1] & ~W[:, :, :1]
    os.environ.pop('NEEDBO')
    if not good.any(): return None
    idx = np.argwhere(good); dens = uniform_filter(good.astype(float), size=3)
    best = None
    for i in np.argsort(-dens[tuple(idx.T)])[:K]:
        c = np.array([ax[k][idx[i][k]] for k in range(5)]); w = band(l, c); m = min(w)
        if best is None or (m, sum(w)) > (best[0], sum(best[2])): best = (m, c, w)
    m, c, w = best
    return dict(rb=int(m), cell=[int(x) for x in c], bands=w, dS=round(inside_ring(l, c), 1))
