# T128e 레이저 자리 훑기: 본 맵 2 L 창(이기는 (A,N)가 있는 L 비율)·WIN 합 · 능력 무효 배율 · 본 맵 1 코어 L 창.
# 사용: python t128elas.py x y aim reach per
import sys, numpy as np, sim33, t128e_lay as Y
from t128e import tab
x, y, aim, reach, per = map(float, sys.argv[1:6]); per = int(per)
Y.LASER = dict(p=(x, y), kind='laser', aim=aim, reach=reach, period=per, phase=0.0)
Ls = range(0, per, 3); w = []; w1 = []
for L in Ls:
    t, idle, Ns = tab(Y.main2(0), As=range(0, 151, 6), L=L, maxf=1500); w.append(int(t.sum()))
    AA, NN = [g.ravel() for g in np.meshgrid(np.arange(0, 151, 12), np.arange(4, 41, 6), indexing='ij')]
    o = sim33.run(Y.main1(room_on=False), L+AA, L+AA+NN, L=L, maxf=L+900); w1.append(int((o['res'] == 17).sum()))
w = np.array(w); w1 = np.array(w1)
off = 0
for L in Ls:
    lay = Y.main2(0); lay['turret'] = [dict(Y.LASER, item='ability_off')]
    off += int(tab(lay, As=range(0, 151, 6), L=L, maxf=1500)[0].sum())
print('main2 L-window', ''.join('#' if v > 0 else '.' for v in w), (w > 0).sum(), '/', len(w), 'sum', w.sum(), 'off x%.2f' % (off / max(w.sum(), 1)))
print('main1 L-window', ''.join('#' if v > 0 else '.' for v in w1), (w1 > 0).sum(), '/', len(w1), 'min', w1.min(), 'max', w1.max())
