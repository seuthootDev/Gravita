# python t137e_plot.py <json> <idx> out.png : 좋은 승리 가장 깊은 칸 + 이긴 칸 표본 궤적
import sys, json, numpy as np, t137e_g as S, t137e_h as H
from scipy.ndimage import distance_transform_edt
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
B = json.load(open(sys.argv[1])); l = B[int(sys.argv[2])][1] if isinstance(B, list) else B; st = (3, 4, 2)
ax, o = S.lattice(l, st); W = o['res'] == 1; G = W & ~W[..., :1] & ~W[..., -1:]; good = S.goodmask(o, G)
D = distance_transform_edt(np.pad(good, ((0, 0), (0, 0), (0, 1))), sampling=st)[..., :-1]; j = np.unravel_index(np.argmax(D), D.shape)
L, A, N = int(ax[0][j[0]]), int(ax[1][j[1]]), int(ax[2][j[2]]); print('best', L, A, N, 'depth', D[j])
LS = ax[0]; print('L good', ''.join('#' if good[i].any() else ('w' if W[i].any() else '.') for i in range(len(LS))))
print('A good (L best)', ''.join('#' if good[j[0], a].any() else ('w' if W[j[0], a].any() else '.') for a in range(len(ax[1]))))
print('N good (L,A best)', ''.join('#' if good[j[0], j[1], n] else ('w' if W[j[0], j[1], n] else '.') for n in range(len(ax[2]))))
idx = np.argwhere(W); rng = np.random.default_rng(0); runs = []
for i in rng.choice(len(idx), min(25, len(idx)), replace=False):
    a, b, c = idx[i]; runs.append(((int(LS[a]), int(ax[1][b]), int(ax[2][c])), 'gray' if not good[a, b, c] else 'lightblue'))
runs.append(((L, A, N), 'b')); runs.append(((L, 0, 0), 'k'))
for p in l['planets']: print(p)
print('refl', l['refl'], 'sun', l['sun'], 'ship', l['ship'], l['v0'], 'fuel', l['fuel'], 'G', l['G'])
H.draw(l, runs, sys.argv[3])
