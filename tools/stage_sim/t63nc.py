# T63(나) 구름 자리: 이기는 입력(Goal+폭풍)에서 결정 순간(A2 = 떠나기 시작, A2+길이 = 손 떼기) 위치 분포.
import sys, json, numpy as np
import t63n as T
from sim9 import HB, HULL_R, REACH
G = tuple(map(int, sys.argv[1].split(','))); ST = tuple(map(int, sys.argv[2].split(',')))
X, Y, al, o = T.traces()
tg = T.first_hit(X, Y, al, G, 26 + REACH); ts = T.first_hit(X, Y, al, ST, 40 * HB + HULL_R)
W = (tg < ts) & (tg < 10**6)
_, best, hold = T.score(np.where(W, tg, 10**6)); print('WIN', W.sum(), 'best', best, 'hold', hold)
i = np.where(W & (T.Ln != 999))[0]
for nm, fr in (('start', T.A2[i]), ('end', T.A2[i] + T.Ln[i])):
    px = X[fr, i]; py = Y[fr, i]
    print(nm, 'x', np.percentile(px, [0, 10, 50, 90, 100]).round(), 'y', np.percentile(py, [0, 10, 50, 90, 100]).round())
# 구름 후보: 중심 격자, 반경 90~130. 결정(시작 또는 끝)이 구름 안인 WIN 비율, 금지: 요정 몸체·코로나·폭풍·Goal와 겹침
best_ = []
for cx in range(100, 900, 12):
    for cy in range(60, 600, 12):
        for r in (90, 100, 110, 120, 130):
            if np.hypot(cx - 258, cy - 255) < r + 62 + 10 or np.hypot(cx - 697, cy - 317) < r + 100 + 10: continue
            if np.hypot(cx - 173, cy - 403) < r + 20: continue
            if np.hypot(cx - ST[0], cy - ST[1]) < r + 40 + 10 or np.hypot(cx - G[0], cy - G[1]) < r + 26 + 10: continue
            a = np.hypot(X[T.A2[i], i] - cx, Y[T.A2[i], i] - cy) < r; e = np.hypot(X[T.A2[i] + T.Ln[i], i] - cx, Y[T.A2[i] + T.Ln[i], i] - cy) < r
            best_.append((round(float((a | e).mean()), 2), round(float(a.mean()), 2), round(float(e.mean()), 2), cx, cy, r))
best_.sort(reverse=True); [print(b) for b in best_[:15]]
