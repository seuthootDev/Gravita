# T142a 별 자리: 이긴 입력(거친 격자) 궤적을 모아 후보 점마다 별/WIN(반경 16+REACH)을 잼. 기본 해법 길에서 60 이상 떨어진 점만.
# PER=240 python t142a_star.py <json> L a b a2 b2
import sys, json, numpy as np, sim36, t142a_g as S
l = json.load(open(sys.argv[1])); L0, a, b, a2, b2 = map(int, sys.argv[2:7])
st = (8, 8, 4, 16, 3); ax, o = S.lattice(l, st); W = o['res'] == 1
q = sim36.run(l, [a], [b], A2=[a2], B2=[b2], L=L0, maxf=L0 + 1300, trace=True); base = np.array([[t[0][0], t[1][0]] for t in q['tr']])
from scipy.ndimage import uniform_filter
import os
Wr = W.copy(); Wr[:, :, ax[2] > 32] = False
den = uniform_filter(Wr.astype(float), size=3); idx = np.argwhere(Wr & (den > float(os.environ.get('DEN', 0.5))))
print('robust cells', len(idx), 'of', int(W.sum()))
rng = np.random.default_rng(0); idx = idx[rng.choice(len(idx), min(4000, len(idx)), replace=False)]
xs, ys = np.arange(40, 1400, 20), np.arange(40, 720, 20); hit = np.zeros((len(xs), len(ys))); n = 0
for i in np.unique(idx[:, 0]):
    sel = idx[idx[:, 0] == i]; L = int(ax[0][i]); P = np.array([[ax[k][s[k]] for k in range(1, 5)] for s in sel])
    A = L + P[:, 0]; B = A + P[:, 1]; A2 = B + P[:, 2]; B2 = A2 + P[:, 3]
    tr = sim36.run(l, A, B, A2=A2, B2=B2, L=L, maxf=L + 1300, trace=True)['tr']
    X = np.array([t[0] for t in tr]); Y = np.array([t[1] for t in tr])  # (T, m)
    for j in range(X.shape[1]):
        x_, y_ = X[:, j], Y[:, j]
        d = np.hypot(xs[:, None, None] - x_[None, None, ::2], ys[None, :, None] - y_[None, None, ::2]).min(-1)
        hit += d < 34; n += 1
db = np.hypot(xs[:, None, None] - base[None, None, :, 0], ys[None, :, None] - base[None, None, :, 1]).min(-1)
ratio = hit/n; ok = (db > float(os.environ.get('DB', 60))) & (ratio > 0.05)
for k in np.argsort(-(ok*ratio).ravel())[:20]:
    i, j = np.unravel_index(k, ratio.shape)
    if ok[i, j]: print('star', xs[i], ys[j], 'ratio', round(ratio[i, j], 3), 'dbase', round(db[i, j]))
