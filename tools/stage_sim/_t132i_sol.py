# 기본·별 해법(고운 격자, 실제 여백): python _t132i_sol.py <lay.json>
import sys, json, numpy as np, t132i_s3 as S3
from scipy.ndimage import distance_transform_edt
l = json.load(open(sys.argv[1])); ST = (2, 2, 1); P = 2*int(round(l['geo'][0]['flip']*60))
ax, res, used, br, got = S3.lattice(l, ST, A=(40, 640)); W = res == 1; G = W & ~W[..., -1:] & ~W[..., :1]
print('G', int(G.sum()), 'star/G', round(float((G & got).sum()/G.sum()), 3), 'star/W', round(float((W & got).sum()/W.sum()), 3))
def wrap(M):  # L 주기 이어 붙이기
    return np.concatenate([M, M, M], axis=0)
for nm, M in (('base', G & ~got), ('star', G & got)):
    D = distance_transform_edt(wrap(M), sampling=ST)[len(ax[0]):2*len(ax[0])]; j = np.unravel_index(np.argmax(D), D.shape); v = [int(ax[k][j[k]]) for k in range(3)]
    L, A, N = v; print(nm, 'L A N', v, 'depth', round(float(D[j]), 1), 'launch', L, 'thrust', [L + A, L + A + N], 'used', round(float(used[j]), 3), 'fuel_left', round(l['fuel']*(1 - used[j]), 3) if False else '')
    w = M[j[0], j[1]]; a = M[j[0], :, j[2]]; ll = M[:, j[1], j[2]]
    print('   N', ax[2][w].min(), ax[2][w].max(), '| A', ax[1][a].min(), ax[1][a].max(), '| L', ax[0][ll].tolist())
