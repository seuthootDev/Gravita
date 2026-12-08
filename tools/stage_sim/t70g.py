# T70 Goal·별 칸 지도(배치 고정, env T70/T70C): 튕긴 뒤 추진(A 257~) 계획의 24px 칸 WIN 집합.
#  칸 점수 = A 창(WIN N ≥ 3인 A의 가장 긴 연속, 3프레임 간격) · 이른 추진(A < 250) 닿음 수 · 별 후보(그 칸 WIN의 20~45%만 지나는 다른 칸, 별 A 창).
import sys, numpy as np
from t70c import LAY, EX, L0
import t70r
t70r.L0 = L0; t70r.EX = EX
from t70r import cover, hudmask
AL = np.arange(257, 400, 3); NS = np.arange(1, 61); AE = np.arange(-120, 250, 3)
lay = dict(LAY, G=None)
plans = [(EX + a, n) for a in AL for n in NS]
H, _ = cover(lay, plans, maxf=EX+1000); H = H.reshape(len(AL), len(NS), *H.shape[1:])
He, _ = cover(lay, [(EX + a, n) for a in AE for n in NS[::2]], maxf=EX+1000)
idle, _ = cover(lay, [(0, 0)], maxf=EX+1000)
P = LAY['planets'][0]; sub = [(EX + a, n) for a in AL[::2] for n in NS[::2]]
Hp, _ = cover(dict(lay, planets=[dict(P, item='gravity_off')]), sub, maxf=EX+1000)
Hr, _ = cover(dict(lay, refl=[]), sub, maxf=EX+1000)
off = idle[0] | Hp.any(0) | Hr.any(0) | hudmask(LAY)
early = He.sum(0)


def win_A(W):
    ga = W.sum(1) >= 3; r = m = 0
    for g in ga: r = r+1 if g else 0; m = max(m, r)
    return m*3


res = []
for iy, ix in zip(*np.where(H.any(axis=(0, 1)) & ~off)):
    W = H[:, :, iy, ix]; w = win_A(W)
    if w < 45: continue
    res.append((w, int(ix*24+12), int(iy*24+12), int(W.sum()), int(early[iy, ix])))
res.sort(reverse=True)
ny, nx = H.shape[2:]
for r in res[:15]:
    gx, gy = r[1]//24, r[2]//24; G = H[:, :, gy, gx]; best = None
    for jy in range(ny):
        for jx in range(nx):
            if (jy, jx) == (gy, gx) or off[jy, jx] or abs(jy-gy) + abs(jx-gx) < 3: continue
            S = G & H[:, :, jy, jx]; fr = S.sum() / G.sum()
            if 0.15 <= fr <= 0.45:
                ga = S.any(1); rr = m = 0
                for g in ga: rr = rr+1 if g else 0; m = max(m, rr)
                if best is None or m > best[0]: best = (m*3, jx*24+12, jy*24+12, round(float(fr), 2))
    print(r, '별', best, flush=True)
