# T147a 별 자리: L 고정(위험은 L만 가름) 좋은 승리 궤적을 모아 후보 점마다 별/WIN(반경 34)을 잼. 기본 해법 길에서 DB 이상 떨어진 점만.
# python t147a_star.py <lay.json> L A1,N1,gap,N2
import sys, os, json, itertools, numpy as np, sim40, t147a_g as S
l = json.load(open(sys.argv[1])); L = int(sys.argv[2]); c = [int(x) for x in sys.argv[3].split(',')]
tk = int(np.ceil(l['fuel']*60))
g = np.array(list(itertools.product(range(0, 121, 4), range(4, tk + 1, 2), range(0, 320, 6), range(0, 40, 2)))).T
A = L + g[0]; B = A + g[1]; A2 = B + g[2]; B2 = A2 + g[3]
q = sim40.run(l, A, B, A2=A2, B2=B2, L=L, maxf=L + S.MAXF)
good = (q['res'] == 1) & (q['jet_f'] > 0) & (q['charge_f'] >= 0) & (q['frost_f'] > 0)
print('wins', int((q['res'] == 1).sum()), 'good', int(good.sum()))
a, b, a2, b2 = L + c[0], L + c[0] + c[1], L + c[0] + c[1] + c[2], L + c[0] + c[1] + c[2] + c[3]
base = sim40.run(l, [a], [b], A2=[a2], B2=[b2], L=L, maxf=L + S.MAXF, trace=True)['tr']; base = np.array([[t[0][0], t[1][0]] for t in base])
idx = np.where(good)[0]; rng = np.random.default_rng(0); idx = rng.choice(idx, min(3000, len(idx)), replace=False)
xs, ys = np.arange(40, 1580, 20), np.arange(40, 720, 20); hit = np.zeros((len(xs), len(ys)))
for ch in np.array_split(idx, max(1, len(idx)//500)):
    tr = sim40.run(l, A[ch], B[ch], A2=A2[ch], B2=B2[ch], L=L, maxf=L + S.MAXF, trace=True)['tr']
    X = np.array([t[0] for t in tr]); Y = np.array([t[1] for t in tr])
    for j in range(X.shape[1]):
        d = np.hypot(xs[:, None, None] - X[None, None, ::2, j], ys[None, :, None] - Y[None, None, ::2, j]).min(-1); hit += d < 34
ratio = hit/len(idx)
db = np.hypot(xs[:, None, None] - base[None, None, :, 0], ys[None, :, None] - base[None, None, :, 1]).min(-1)
BODY = {0: 40, 1: 50, 2: 62}
far = np.ones_like(ratio, bool)
for p in l['planets']: far &= np.hypot(xs[:, None] - p['p'][0], ys[None, :] - p['p'][1]) > BODY[p['cls']] + 40
ok = (db > float(os.environ.get('DB', 60))) & (ratio >= 0.15) & (ratio <= 0.35) & far
for k in np.argsort(-(ok*(1 - abs(ratio - 0.25))).ravel())[:15]:
    i, j = np.unravel_index(k, ratio.shape)
    if ok[i, j]: print('star', xs[i], ys[j], 'ratio', round(ratio[i, j], 3), 'dbase', round(db[i, j]))
