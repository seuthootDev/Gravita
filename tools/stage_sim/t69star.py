# T69 별 칸: WIN 계획(A × N)의 궤적이 지나는 24px 칸마다 별 WIN 집합. 별/WIN 비율 0.08~0.4, 저장 기본 해법이 안 지나는 칸,
#  별 A 창(별 WIN 길이가 있는 A 최장 연속) 순. 사용: T69="..." python t69star.py <기본A> <기본N>
import sys, numpy as np
from t69c import LAY, P0
from t69r import cover, hudmask
from sim16 import run
p = P0[0]; A0 = int(sys.argv[1]); N0 = int(sys.argv[2])
As = np.arange(p-5, p+125); NS = np.arange(0, 31)
AA, NN = np.meshgrid(As, NS, indexing='ij')
W = (run(LAY, AA.ravel(), (AA+NN).ravel(), L=0, maxf=900)['res'] == 1).reshape(AA.shape)
H = cover(LAY, As, NS)  # Goal 포함 → WIN 궤적은 Goal에서 끝남
base = cover(LAY, np.array([A0]), np.array([N0]))[0, 0]
hm = hudmask(*base.shape); out = []
gx, gy = LAY['G']
for iy, ix in zip(*np.where(H.any(axis=(0, 1)) & ~base & ~hm)):
    x = ix*24+12; y = iy*24+12
    if np.hypot(x-gx, y-gy) < 80: continue
    S = H[:, :, iy, ix] & W; fr = S.sum()/max(1, W.sum())
    if not (float(sys.argv[3]) if len(sys.argv) > 3 else 0.08) <= fr <= 0.4: continue
    rowA = S.any(axis=1); r = m = 0
    for g in rowA: r = r+1 if g else 0; m = max(m, r)
    aw = np.where(rowA)[0]
    out.append((m, x, y, round(float(fr), 3), int(S[:, -1].sum()), int(As[aw.min()]-p), int(As[aw.max()]-p)))
out.sort(reverse=True)
for o in out[:25]: print(o)
