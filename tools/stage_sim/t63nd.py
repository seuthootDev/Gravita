# T63(나) Goal(708,160)에 닿는 이기는 길의 방향 퍼짐(반사판 후보 판단용)
import numpy as np, t63n as T
from sim9 import HB, HULL_R, REACH
X, Y, al, o = T.traces()
for G in ((708, 160), (756, 112), (732, 88), (852, 256)):
    tg = T.first_hit(X, Y, al, G, 26 + REACH); ts = T.first_hit(X, Y, al, (844, 168), 40 * HB + HULL_R)
    W = (tg < 10**6) & (tg < ts) if G == (708, 160) else tg < 10**6; i = np.where(W)[0]; f = tg[i]
    dx = X[f + 3, i] - X[f - 3, i]; dy = Y[f + 3, i] - Y[f - 3, i]; ang = np.degrees(np.arctan2(dy, dx))
    print(G, len(i), 'dir pct', np.percentile(ang, [5, 25, 50, 75, 95]).round(), 'pos y spread', np.percentile(Y[f, i], [5, 95]).round(), 'x', np.percentile(X[f, i], [5, 95]).round())
