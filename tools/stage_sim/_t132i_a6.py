import sys, json, numpy as np, t132i_s3 as S3, t132i_s6 as S6, t132i_s as S
from scipy.ndimage import distance_transform_edt
l = json.load(open(sys.argv[1])); print(json.dumps(l))
ax, res, used, br, got = S3.lattice(l, (2, 2, 1), A=(40, 640)); W = res == 1
def dep(M, st=(2, 2, 1)):
    M = np.pad(M, ((0, 0), (0, 0), (0, 1))); D = distance_transform_edt(M, sampling=st); j = np.unravel_index(np.argmax(D), D.shape); return round(float(D[j]), 1), [int(ax[k][min(j[k], len(ax[k]) - 1)]) for k in range(3)]
for nm, m in (('up', (br & 1) == 1), ('upcap', (br & 5) == 5), ('upnocap', (br & 5) == 1), ('dn', (br & 3) == 2), ('none', (br & 3) == 0)):
    M = W & m; d, v = dep(M); print(nm, int(M.sum()), 'depth', d, 'at L A N', v, 'Ls', sorted(set(ax[0][np.argwhere(M)[:, 0]].tolist()))[:40] if M.any() else '')
print('nmax', S3.nmax(l), 'fuel', l['fuel'], 'P', S.per(l), 'Lw', round(float(W.any(axis=(1, 2)).mean()), 3), 'hold', round(float(W[..., -1].sum()/W.sum()), 3))
