# T142e Stage 115 해법·별 고르기: python t142e_pick.py [var] — 격자(2,2,1)에서 이긴 칸(밀기 끝 < 피날레 진입, 둘 다 튕김) 중 EDT 가장 깊은 점, 별 후보 평가
import sys, os, json, copy, numpy as np, sim36, t142e_g as g, t142e_lay2 as t, t142e_fchk as fc
from scipy.ndimage import distance_transform_edt
var = sys.argv[1] if len(sys.argv) > 1 else ''
l = fc.V(t.base(), var) if var else t.base()
st = tuple(int(x) for x in os.environ.get('ST', '4,2,1').split(',')); LS = np.arange(0, 720, st[0]); AS = np.arange(0, 150, st[1]); NS = np.arange(0, g.nmax(l) + 1, st[2])
a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel(); W = np.zeros((len(LS), len(AS), len(NS)), bool)
for i, L in enumerate(LS):
    q = sim36.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + 2000)
    ok = (np.asarray(q['res']) == 1) & (n > 0) & (np.asarray(q['bounces']) >= int(os.environ.get('BO', 2))) & ((L + a + n) < np.asarray(q['fin_f']))
    if os.environ.get('GOT'): ok &= np.asarray(q['got']) > 0
    W[i] = ok.reshape(len(AS), len(NS))
D = distance_transform_edt(np.pad(W, ((1, 1), (1, 1), (1, 1))), sampling=st)[1:-1, 1:-1, 1:-1]
i, j, k = np.unravel_index(np.argmax(D), D.shape); print(var or 'base', 'W', int(W.sum()), 'best', int(LS[i]), int(AS[j]), int(NS[k]), 'depth', round(float(D.max()), 1))
np.save(f'_t142e_W{var}{os.environ.get("GOT", "")}.npy', W)
