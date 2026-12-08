# T66 별 자리: 길이 N별 궤적(소행성 없음, Goal 있음) → 칸마다 별을 먹고 WIN인 N 집합. 기본 해법 N(BASE)은 안 지나야 함.
# python t66star.py BASE_N
import sys, numpy as np, sim16 as S
from t66c import LAY
from t40 import runs
BN = int(sys.argv[1]); F = 120; Ns = np.arange(0, F+1)
o = S.run(dict(LAY, ast=[]), np.zeros(len(Ns), int), Ns, L=0, maxf=900, trace=True)
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); win = o['res'] == 1
out = []
for gx in range(40, 1120, 8):
    for gy in range(40, 610, 8):
        if np.hypot(gx-740, gy-450) < 90 or abs(gy-330) < 40: continue
        hit = (np.hypot(X-gx, Y-gy) < 34).any(0) & win
        if hit[BN] or hit[0]: continue
        r = runs(Ns, hit)
        if not r: continue
        a, b = max(r, key=lambda t: t[1]-t[0])
        if b == F and a > BN: out.append((b-a+1, gx, gy, a, b, len(r)))
out.sort(key=lambda t: (t[3] < 84 and t[4] < 84, t[0]), reverse=True)
for t in out[:30]: print(t)
