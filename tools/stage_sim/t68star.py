# T68 별 칸: Goal 넣은 궤적으로 24px 칸마다 별 WIN(L,N) → 별 창(별 WIN N 연속 >= 10인 L 연속), 별/WIN 비율.
import numpy as np
from t68c import LAY, maxrun, longest
from t68g import cover, CELL
step = 3; Ls = np.arange(0, 360, step); NS = np.arange(0, 91)
d = np.load('_t68/c.npz'); W = d['W']  # (L, N) 같은 step 3이어야 함
H = cover(LAY, Ls, NS)
ny, nx = H.shape[2:]; out = []
gx, gy = LAY['G']
for iy in range(ny):
    for ix in range(nx):
        x = ix*CELL+12; y = iy*CELL+12
        if np.hypot(x-gx, y-gy) < 90 or np.hypot(x-1080, y-308) < 100 or (x > 840 and y > 600): continue
        S = H[:, :, iy, ix] & W
        if not S.any(): continue
        sg, ss = longest([maxrun(s) >= 10 for s in S], list(Ls))
        hold = float(S[:, -1].sum()/max(1, W[:, -1].sum()))
        out.append((sg*step, x, y, round(float(S.sum()/W.sum()), 3), ss, round(hold, 2)))
out = [r for r in out if 0.03 <= r[3] <= 0.5]; out.sort(key=lambda r: (r[5], -r[0]))
for r in out[:25]: print(r)
