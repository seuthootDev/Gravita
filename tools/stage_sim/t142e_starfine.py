# T142e 별 해법 고르기(1프레임 격자): 별 승리 칸에서 L·A·N 축별 띠 폭(연속 길이)의 최소가 가장 큰 점
import sys, numpy as np, sim36, t142e_g as g, t142e_lay2 as t
l = t.base()
if len(sys.argv) > 2: l['star'] = (float(sys.argv[1]), float(sys.argv[2]))
LS = np.arange(int(sys.argv[3]) if len(sys.argv) > 3 else 28, int(sys.argv[4]) if len(sys.argv) > 4 else 72); AS = np.arange(0, 150); NS = np.arange(0, g.nmax(l) + 1)
a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel(); S = np.zeros((len(LS), len(AS), len(NS)), bool)
for i, L in enumerate(LS):
    q = sim36.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + 2000)
    ok = (np.asarray(q['res']) == 1) & (n > 0) & (np.asarray(q['got']) > 0) & ((L + a + n) < np.asarray(q['fin_f']))
    S[i] = ok.reshape(len(AS), len(NS))
def width(ax):
    Wm = np.moveaxis(S, ax, -1); out = np.zeros(Wm.shape)
    for idx in np.ndindex(Wm.shape[:-1]):
        r = Wm[idx]
        if not r.any(): continue
        k = 0
        while k < len(r):
            if r[k]:
                e = k
                while e < len(r) and r[e]: e += 1
                out[idx][k:e] = e - k; k = e
            else: k += 1
    return np.moveaxis(out, -1, ax)
w0, w1, w2 = width(0), width(1), width(2); m = np.minimum(np.minimum(w0, w1), w2)
i, j, k = np.unravel_index(np.argmax(m), m.shape)
print('star', l.get('star'), 'cells', int(S.sum()), 'best L', int(LS[i]), 'A', int(AS[j]), 'N', int(NS[k]), 'widths L/A/N', w0[i, j, k], w1[i, j, k], w2[i, j, k])
mm = np.minimum(w1, w2)
for i in range(0, len(LS), 3):
    j, k = np.unravel_index(np.argmax(mm[i]), mm[i].shape); print('L', int(LS[i]), 'A', int(AS[j]), 'N', int(NS[k]), 'w L/A/N', w0[i, j, k], w1[i, j, k], w2[i, j, k])
