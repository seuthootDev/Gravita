# T152h 넷째 바퀴: 기본 해법에서 N2만 바꿀 때 길이 어디서 같아지는지(연료 바닥) + 기본 길과의 최대 거리
import json, numpy as np, t152h_fast as F, t152c_g as g
o, l, S = json.load(open('t152h_b7.json'))[0]; SOL = [1956, 12, 17, 50, 40]
N2 = list(range(20, 121, 4)); z = F.run(l, *[[SOL[0]]*len(N2), [12]*len(N2), [17]*len(N2), [50]*len(N2), N2], maxf=1000, trace=True)
x = np.array([t[0] for t in z['tr']]); y = np.array([t[1] for t in z['tr']]); print(z.keys())
b = N2.index(40)
for j, n in enumerate(N2):
    fr = int(z['fr'][j]); fb = int(z['fr'][b]); P = np.stack([x[:fr, j], y[:fr, j]], 1); B = np.stack([x[:fb, b], y[:fb, b]], 1)
    d = [float(np.min(np.hypot(*(B - p).T))) for p in P[::5]]
    print(n, 'res', int(z['res'][j]), 'fr', fr, 'maxd', round(max(d)), 'end', P[-1].round())
