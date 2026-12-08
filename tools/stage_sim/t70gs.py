# T70 Goal + 별 쌍 탐색(배치 고정, env T70/T70C): 튕긴 뒤 추진 계획(A 257~400 × N 1~60)의 24px 칸 첫 방문 프레임.
#  Goal 칸 g: WIN = g 방문. 별 칸 s: 별 WIN = s 첫 방문 < g 첫 방문. 점수 = 별 줄 수(별 N 연속 ≥ 6인 A 줄) · 기본 줄(별 아닌 WIN N이 42~57 안에 있는 A 줄).
import sys, numpy as np
from sim16 import run
from t70c import LAY, EX, L0
import t70r; t70r.L0 = L0; t70r.EX = EX
from t70r import cover, hudmask
C = 24; AL = np.arange(110, 300, 3); NS = np.arange(1, int(round(LAY["fuel"]*60)) + 1)
lay = dict(LAY, G=None)
A = np.repeat(EX + AL, len(NS)); N = np.tile(NS, len(AL))
o = run(lay, A, A+N, L=L0, maxf=EX+1000, trace=True)
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
Fn = X.shape[0]; fr = np.where(o['res'] == 0, 10**9, o['fr'])
nx = 1400//C; ny = 756//C; cx = (np.arange(nx)+0.5)*C; cy = (np.arange(ny)+0.5)*C
INF = 30000; F = np.full((len(A), ny, nx), INF, np.int32)
for j in range(len(A)):
    m = min(Fn, fr[j]-1-L0)
    for k in range(0, m, 2):
        px = X[k, j]; py = Y[k, j]
        ix = int(px//C); iy = int(py//C)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                jx = ix+dx; jy = iy+dy
                if 0 <= jx < nx and 0 <= jy < ny and F[j, jy, jx] == INF and (px-cx[jx])**2 + (py-cy[jy])**2 < 44**2:
                    F[j, jy, jx] = k
idle, _ = cover(lay, [(0, 0)], maxf=EX+1000)
P = LAY['planets'][0]; sub = [(EX + a, n) for a in AL[::2] for n in NS[::2]]
Hp, _ = cover(dict(lay, planets=[dict(P, item='gravity_off')]), sub, maxf=EX+1000)
Hr, _ = cover(dict(lay, refl=[]), sub, maxf=EX+1000)
off = idle[0] | Hp.any(0) | Hr.any(0) | hudmask(LAY)
NA = len(AL)


def runlen(v):
    r = m = 0
    for x in v: r = r+1 if x else 0; m = max(m, r)
    return m


out = []
for gy, gx in zip(*np.where((F < INF).any(0) & ~off)):
    Fg = F[:, gy, gx]; Wg = (Fg < INF).reshape(NA, -1)
    wa = runlen(Wg.sum(1) >= 3)
    if wa < 20: continue
    smask = np.zeros((ny, nx), bool)
    best = (0,)
    Sall = (F < Fg[:, None, None]) & (Fg < INF)[:, None, None]
    for sy, sx in zip(*np.where(Sall.any(0) & ~off)):
        if abs(sy-gy) + abs(sx-gx) < 3: continue
        S = Sall[:, sy, sx].reshape(NA, -1)
        fr_ = S.sum() / Wg.sum()
        if fr_ > 0.45: continue
        srows = sum(runlen(s) >= int(__import__("os").environ.get("T70SW", 6)) and not s[-1] for s in S)
        base = sum(((w & ~s)[int(len(NS)*.7)-1:int(len(NS)*.95)]).any() for w, s in zip(Wg, S))
        sc = min(srows, 30) + min(base, 30)
        if sc > best[0]: best = (sc, srows*3, base*3, int(sx*C+12), int(sy*C+12), round(float(fr_), 2))
    out.append((best[0], wa*3, int(gx*C+12), int(gy*C+12), best))
out.sort(reverse=True)
for r in out[:15]: print(r)
