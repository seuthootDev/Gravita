# T60 칸 고르기: 배치 하나에서 칸마다 WIN을 "바로 잇기"(A2 − B1 < GAP, 첫 바퀴) / "한 바퀴 돌고"(A2 − B1 ≥ GAP)로 나눠 센다.
# 능력 끔 WIN 0, 방치·중력 끔으로 안 닿는 칸만. python t60c.py "<lay>" [GAP]
import sys, numpy as np, t60s as T
lay = eval(sys.argv[1]); GAP = int(sys.argv[2]) if len(sys.argv) > 2 else 100
F = int(round(lay['fuel'] * 60)); B1, A2 = T.grid(F)
arr, o = T.arrival(lay, B1, A2); off, _ = T.arrival(lay, B1, A2, ability_on=False)
idle, _ = T.arrival(lay, np.array([0]), np.array([99999]))
R = arr < 10 ** 9; Ro = (off < 10 ** 9).sum(1)
early = (A2 - B1) < GAP
p = lay['planets'][0]['p']
ok = (T.CX > 50) & (T.CX < 1100) & (T.CY > 50) & (T.CY < 600) & (Ro == 0) & (idle[:, 0] == 10 ** 9) & (np.hypot(T.CX - p[0], T.CY - p[1]) > 120)
ok &= ~((T.CX < 420) & (T.CY < 120)) & ~((T.CX > 640) & (T.CY > 440))
ne = (R & early[None, :]).sum(1); nl = (R & ~early[None, :]).sum(1)
idx = np.nonzero(ok & (nl >= 15))[0]
idx = idx[np.argsort(ne[idx] - 0.2 * nl[idx])][:15]
for c in idx: print(T.CX[c], T.CY[c], 'early', ne[c], 'late', nl[c], 'B1', np.unique(B1[R[c] & ~early]))
