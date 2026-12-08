# T67 별 자리: WIN 계획(L 2프레임 × N 1프레임)의 궤적(Goal 닿기 전)이 지나는 12px 칸(별 반경 34 ≈ 3칸 팽창).
#  별 칸 점수 = 별 창(별 WIN 길이 연속 ≥ 10인 L 연속), 별 WIN / 전체 WIN 비율. 사용: python t67star.py '<lay json>' L0 L1
import sys, json, numpy as np
from scipy.ndimage import binary_dilation
from sim16 import run
lay = json.loads(sys.argv[1]); L0, L1 = int(sys.argv[2]), int(sys.argv[3]); LS = 2
C = 12; NX, NY = 96, 54; NF = int(round(lay['fuel']*60)); Ns = np.arange(0, NF + 1)
yy, xx = np.mgrid[-3:4, -3:4]; K = (np.hypot(xx, yy)*C <= 34 + 4)
Ls = list(range(L0, L1, LS)); WIN = np.zeros((len(Ls), len(Ns)), bool); V = np.zeros((len(Ls), len(Ns), NY, NX), bool)
for i, L in enumerate(Ls):
    o = run(lay, np.full(len(Ns), L), L + Ns, L=L, maxf=1500, trace=True)
    WIN[i] = o['res'] == 1
    for k, (x, y, *_) in enumerate(o['tr']):
        f = L + k; al = WIN[i] & (f < o['fr'])
        cx = (x // C).astype(int); cy = (y // C).astype(int)
        ok = al & (cx >= 0) & (cx < NX) & (cy >= 0) & (cy < NY); j = np.where(ok)[0]
        V[i, j, cy[j], cx[j]] = True
    for j in np.where(WIN[i])[0]: V[i, j] = binary_dilation(V[i, j], K)
tot = WIN.sum(); print('WIN total', tot)
res = []
for cy in range(5, 40):
    for cx in range(8, 92):
        S = V[:, :, cy, cx] & WIN
        if not S.any(): continue
        frac = S.sum()/tot
        if frac > 0.35: continue
        good = []
        for i in range(len(Ls)):
            r = m = 0
            for v in S[i]: r = r + 1 if v else 0; m = max(m, r)
            good.append(m >= 10)
        b = r = 0
        for g in good: r = r + 1 if g else 0; b = max(b, r)
        res.append((b*LS, round(float(frac), 3), cx*C+6, cy*C+6))
res.sort(reverse=True)
for r in res[:25]: print(r)
