# T60 별 자리 찾기: 기본 배치(Goal 포함)의 WIN 입력(B1 × A2 × L2)들의 궤적이 지나는 24px 칸 중
# 별 WIN 비율 10~45%, 저장 기본 해법(BASE)이 안 지나는 칸. python t60star.py "<lay>" B1 A2 L2
import sys, numpy as np, sim14 as S, t60s as T
from t40 import runs
lay = eval(sys.argv[1]); bB1, bA2, bL2 = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
F = int(round(lay['fuel'] * 60))
P = [(b, a, l) for b in range(4, F + 1) for a in range(150, 320, 2) for l in (12, 16, 20, 24, 40)]
B1 = np.array([p[0] for p in P]); A2 = np.array([p[1] for p in P]); L2 = np.array([p[2] for p in P]); n = len(P)
o = S.run(lay, np.zeros(n, int), B1, A2=A2, B2=A2 + L2, maxf=900, trace=True)
W = o['res'] == 1; print('WIN', W.sum(), 'of', n)
X = np.array([t[0] for t in o['tr']])[:, W]; Y = np.array([t[1] for t in o['tr']])[:, W]
fr = o['fr'][W]; Tn = len(X); alive = np.arange(Tn)[:, None] < fr[None, :]
hit = np.zeros((len(T.CX), W.sum()), bool)
for t in range(0, Tn):
    d2 = (T.CX[:, None] - X[t][None, :]) ** 2 + (T.CY[:, None] - Y[t][None, :]) ** 2
    hit |= (d2 < 34 ** 2) & alive[t][None, :]
ib = np.nonzero((B1[W] == bB1) & (A2[W] == bA2) & (L2[W] == bL2))[0]
assert len(ib) == 1, 'base not WIN'
share = hit.mean(1); p = lay['planets'][0]['p']
ok = (share > 0.08) & (share < 0.45) & ~hit[:, ib[0]] & (np.hypot(T.CX - p[0], T.CY - p[1]) > 90) \
    & (np.hypot(T.CX - lay['G'][0], T.CY - lay['G'][1]) > 80)
for c in np.nonzero(ok)[0][np.argsort(-share[ok])][:20]:
    h = hit[c]; bs = np.unique(B1[W][h])
    wa = [(int(b), runs(np.arange(150, 320, 2), np.isin(np.arange(150, 320, 2), A2[W][h & (B1[W] == b)]))) for b in bs]
    print(T.CX[c], T.CY[c], 'share', round(float(share[c]), 2), wa[:6])
