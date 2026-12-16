import sys, json, numpy as np, sim33, t132i_s3 as S3, t132i_s as S
from scipy.ndimage import distance_transform_edt
l = json.load(open(sys.argv[1])); y0 = l['ship'][1]
lc = dict(l, clouds=[dict(p=(800.0, y0 - 1400.0), r=1330.0)])  # 표식: 위 갈래(구름 = 물리 없음, 시뮬 분류용)
st = (2, 2, 1); ax, res, used, br, got = S3.lattice(lc, st, A=(40, 640)); W = res == 1
LS, AS, NS = ax; cl = np.zeros(W.shape, bool)
a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel()
for i, L in enumerate(LS):
    q = sim33.run(lc, L + a, L + a + n, L=int(L), maxf=int(L) + 1500); cl[i] = (q['cloud_f'] > 0).reshape(W.shape[1:])
def dep(M):
    M = np.pad(M, ((0, 0), (0, 0), (0, 1))); D = distance_transform_edt(M, sampling=st); j = np.unravel_index(np.argmax(D), D.shape); return round(float(D[j]), 1), [int(ax[k][min(j[k], len(ax[k]) - 1)]) for k in range(3)]
for nm, m in (('up(geo)', cl), ('up+frost', cl & ((br & 1) == 1)), ('up+cap', cl & ((br & 4) == 4)), ('dn', (br & 3) == 2), ('mid', ~cl & ((br & 2) == 0))):
    M = W & m; print(nm, int(M.sum()), *dep(M))
