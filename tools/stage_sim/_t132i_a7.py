# 고운 격자(2,2,1) 좋은 승리 깊이: python _t132i_a7.py <lay.json>
import sys, json, numpy as np, t132i_loc7 as L7
L7.ST = (2, 2, 1); l = json.load(open(sys.argv[1])); s = L7.evals(l); print(s)
import t132i_s3 as S3
from scipy.ndimage import distance_transform_edt
ax, res, used, br, _ = S3.lattice(l, L7.ST, A=L7.AW); W = res == 1; G = W & ~W[..., -1:] & ~W[..., :1]
for nm, m in (('dn', (br & 3) == 2), ('dncap', (br & 7) == 6), ('dnnocap', (br & 7) == 2)):
    M = G & m
    if not M.any(): print(nm, 0); continue
    D = distance_transform_edt(M, sampling=L7.ST); j = np.unravel_index(np.argmax(D), D.shape); v = [int(ax[k][j[k]]) for k in range(3)]
    w = M[j[0], j[1]]; a = M[j[0], :, j[2]]; ll = M[:, j[1], j[2]]
    print(nm, int(M.sum()), 'depth', round(float(D[j]), 1), 'L A N', v, '| N', ax[2][w].min(), ax[2][w].max(), '| A', ax[1][a].min(), ax[1][a].max(), '| L', ax[0][ll].min(), ax[0][ll].max(), ll.sum())
