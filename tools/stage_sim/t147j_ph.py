# T147j 불안정 웜홀 박자 훑기(길은 그대로): ph마다 창·A 비율·밀기 하나 빼기·꾹. python t147j_ph.py <in.json> <번호>
import sys, json, numpy as np, t147j_g as g, t147j_lay as LY
d = json.load(open(sys.argv[1])); o, l, S = d[int(sys.argv[2])]; X = LY.fine_X(l, S, 120, 2000); T = int(l['fuel']*60)
h = [X[0], np.arange(0, 330, 2), np.full(165, T + 40), np.zeros(165, int), np.zeros(165, int)]; R = {}
for k, Y in (('all', X), ('no1', g.z(X, 2)), ('no2', g.z(X, 4)), ('hold', h)):
    q = [g.go(l, g.fl_([x] + Y[1:])) for x in np.array_split(Y[0], 6)]; w0 = np.concatenate([a['w0'].reshape(-1, len(Y[1])) for a in q]); t = (np.concatenate([a['fr'].reshape(-1, len(Y[1])) for a in q]) + Y[0][:, None] - 1) % 240; R[k] = (w0, t)
print('ph now', l['ph'], 'n0', R['all'][0].sum(), 'L0', R['all'][0].any(1).mean().round(3), 'arrival hist', np.histogram(R['all'][1][R['all'][0]], 12, (0, 240))[0].tolist())
for p in range(0, 240, 10):
    W = {k: w & ((t + p) % 240 < 120) for k, (w, t) in R.items()}; w = W['all']; A = w.any(1); n = max(1, A.sum()); w0 = R['all'][0]
    print(p, 'Lw', A.mean().round(3), 'n', w.sum(), 'share', (w.sum()/w0.sum()).round(2), 'both', ((A & (w0 & ~w).any(1)).sum()/n).round(2), 'no1', W['no1'].sum(), 'no2', W['no2'].sum(), ((W['no2'].any(1) & A).sum()/n).round(2), 'hold', W['hold'].sum(), ((W['hold'].any(1) & A).sum()/n).round(2))
