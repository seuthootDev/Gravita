# T62 별 자리 찾기: 기본 WIN 입력(B1 목록 x A2 x 길이)의 궤적에서, 별 반경(16 + REACH) 안을 Goal 전에 지나는 비율이
# 15~40%이고 기본 해법(BASE)은 지나지 않는 자리. 점수 = 별 WIN 이 한 B1 안 A2 연속 폭.
import sys, numpy as np
import t62c, sim14 as S
from t62c import lay, table
from t60s import CX, CY
BASE = tuple(int(x) for x in sys.argv[1].split(','))  # b1,a2,len
B1S = [int(x) for x in sys.argv[2].split(',')]
l = lay(); rows = []
for b1 in B1S:
    A2, Ln, o = table(l, b1, a2s=range(100, 240, 2)); W = (o['res'] == 1) & (Ln != 999)
    rows += [(b1, int(a), int(n), int(f)) for a, n, f in zip(A2[W], Ln[W], o['fr'][W])]
R = np.array(rows); n = len(R); print('WIN runs', n)
o = S.run(l, np.zeros(n, int), R[:, 0], A2=R[:, 1], B2=R[:, 1] + R[:, 2], maxf=int(R[:, 3].max()) + 2, trace=True)
X = np.array([t[0] for t in o['tr']], np.float32); Y = np.array([t[1] for t in o['tr']], np.float32)
T = len(X); alive = np.arange(T)[:, None] < (R[:, 3] - 1)[None, :]
bi = np.nonzero((R[:, 0] == BASE[0]) & (R[:, 1] == BASE[1]) & (R[:, 2] == BASE[2]))[0]
assert len(bi), 'base not WIN'
sun = l['sun'][0]['p']; pl = l['planets'][0]['p']; G = l['G']
ok = (CX > 60) & (CX < 1090) & (CY > 60) & (CY < 590) & ~((CX < 420) & (CY < 120)) & ~((CX > 560) & (CY > 470))
ok &= (np.hypot(CX - sun[0], CY - sun[1]) > 125) & (np.hypot(CX - pl[0], CY - pl[1]) > 90) & (np.hypot(CX - G[0], CY - G[1]) > 80)
hit = np.zeros((len(CX), n), bool)
for t in range(0, T, 1):
    a = alive[t]
    if not a.any(): break
    d = (CX[:, None] - X[t][None, :]) ** 2 + (CY[:, None] - Y[t][None, :]) ** 2
    hit |= (d < 34.0 ** 2) & a[None, :]
res = []
for c in np.nonzero(ok)[0]:
    h = hit[c]; fr = h.mean()
    if hit[c, bi[0]] or not (0.12 <= fr <= 0.45): continue
    best = 0
    for b1 in B1S:
        a = np.unique(R[h & (R[:, 0] == b1), 1]); cur = bb = 1 if len(a) else 0
        for i in range(1, len(a)):
            cur = cur + 1 if a[i] - a[i - 1] == 2 else 1; bb = max(bb, cur)
        best = max(best, bb * 2)
    res.append((best, round(float(fr), 2), int(CX[c]), int(CY[c])))
res.sort(reverse=True)
for r in res[:25]: print(r)
