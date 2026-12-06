# T39 Goal 재배치: shift 350 배치에서 Goal 칸마다 같은 L 기준 창(거친 격자 L4·길이3)을 잰다. 아이템 바·출발 패널·안내 줄 밖만.
import sys, json, numpy as np
import t39s2 as S
from sim9m import GX, GY
from t39g import C, shifted
lay = shifted(C, 350); lay.pop('G')
Ls = np.arange(0, 600, 4); lens, Ha, ff = S.grid(lay, Ls, 3)
R = Ha[:, :-1]; run_ok = np.zeros(R.shape[:1]+R.shape[2:], bool); c = np.zeros_like(run_ok, int)
for j in range(R.shape[1]): c = np.where(R[:, j], c+1, 0); run_ok |= c >= 10
G = run_ok | Ha[:, -1]; la = np.array(lens[:-1]); B = R[:, (la >= .7*ff) & (la <= .95*ff)].any(1); anyW = Ha.any(1)
for k in range(2):
    mo = [i != k for i in range(2)]; _, Hk, _ = S.grid(lay, Ls, 3, moon_on=mo); G &= ~Hk.any(1)
out = []
for a, gx in enumerate(GX):
    for b, gy in enumerate(GY):
        hidden = gx > 660 and gy > 450
        okc = S.cell_ok(lay, gx, gy)
        v = G[:, a, b]; w, bs = S.runs(v, 0)
        if w == 0: continue
        early = bool(anyW[Ls < 32, a, b].any())
        out.append((w*4, hidden, okc, int(Ls[bs[0]]), int(Ls[bs[1]]), [int(gx), int(gy)], bool(B[bs[0]:bs[1]+1, a, b].any()), early))
out.sort(reverse=True)
for o in out[:30]: print(o)
