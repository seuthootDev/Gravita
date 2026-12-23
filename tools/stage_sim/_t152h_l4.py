# T152h 넷째 바퀴: 기본 해법에서 L만 바꿀 때 길이 얼마나 갈라지는지
import json, numpy as np, t152h_g as h, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]
Ls = list(range(1940, 1976)); n = len(Ls); z = F.run(l, Ls, [12]*n, [17]*n, [50]*n, [40]*n, maxf=1000, trace=True)
x = np.array([t[0] for t in z['tr']]); y = np.array([t[1] for t in z['tr']]); b = Ls.index(1956); fb = int(z['fr'][b]); B = np.stack([x[:fb, b], y[:fb, b]], 1)
for j, L in enumerate(Ls):
    fr = int(z['fr'][j]); P = np.stack([x[:fr, j], y[:fr, j]], 1); d = np.array([float(np.min(np.hypot(*(B - p).T))) for p in P[::5]])
    k = int(np.argmax(d)); print(L, int(z['res'][j]), fr, 'maxd', round(d.max()), 'at', P[::5][k].round(), 'frames>30px', int((d > 30).sum()*5))
