# T115 Stage 65 퍼즐 배치 탐색(sim28, 포대 없이 1단계): 길 → 정거장 → 행성(속력 심판) → 문 칸.
#  각 행성 자리마다 N1 × D2 × N2 궤적을 그려 24px 칸마다 "문 반경 38 안에 닿는 입력 집합"을 만들고 조건으로 거른다.
#  사용: python t115g.py <초> [cls]  → 후보 줄(json)
import os, sys, json, time, numpy as np
import sim28 as S
from t115x import BASE, chf
C = 24; GR = 38; W, H = 1500, 900; NX, NY = W//C, H//C
N1s = np.arange(0, 46, 3); D2s = np.array([0, 12, 24, 40]); N2s = np.arange(0, 46, 3)
NN1, DD, NN2 = (v.ravel() for v in np.meshgrid(N1s, D2s, N2s, indexing='ij'))
OFF = [(i, j) for i in range(-2, 3) for j in range(-2, 3)]


def cover(lay, maxf=1100, **kw):
    c = chf(lay, np.zeros(len(N1s), int), N1s, **kw); cmap = dict(zip(N1s, c))
    cc = np.array([cmap[n] for n in NN1]); A2 = np.where(cc >= 0, cc + 1 + DD, 10**6)
    o = S.run(lay, np.zeros(len(NN1), int), NN1, L=0, A2=A2, B2=A2 + NN2, maxf=maxf, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])  # (F, n)
    fr = o['fr']; n = len(NN1); M = np.zeros((n, NX*NY), bool)
    F = X.shape[0]; alive = np.arange(F)[:, None] <= fr[None, :]
    for (i, j) in OFF:
        cx = np.floor(X/C).astype(int) + i; cy = np.floor(Y/C).astype(int) + j
        ok = alive & (cx >= 0) & (cx < NX) & (cy >= 0) & (cy < NY)
        d = np.hypot(X - (cx*C + C/2), Y - (cy*C + C/2)); ok &= d < GR
        f_, e_ = np.nonzero(ok); M[e_, cy[f_, e_]*NX + cx[f_, e_]] = True
    return M, o


def score(lay):
    M, o = cover(lay)
    if (o['res'] == 2).mean() > 0.9: return []
    Mc, _ = cover(lay, charger_on=False)
    Mg, _ = cover(lay, grav=False)
    n = M.shape[0]; win = M.sum(0); idle = M[(NN1 == 0) & (NN2 == 0)].any(0)
    hold = M[(NN1 == 45) & (DD == 0) & (NN2 == 45)].any(0)
    ok = (win >= 0.04*n) & (win <= 0.4*n) & ~idle & ~hold & (Mc.sum(0) <= 0.1*win) & (Mg.sum(0) <= 0.25*np.maximum(win, 1))
    out = []
    for c in np.where(ok)[0]:
        x, y = (c % NX)*C + C//2, (c//NX)*C + C//2
        if x < 820 or y < 60 or y > 840: continue
        p = lay['planets'][0]['p']
        if np.hypot(x - p[0], y - p[1]) < S.PLANET[lay['planets'][0]['cls']][0] + 60: continue
        out.append((int(win[c]), int(Mc.sum(0)[c]), int(x), int(y)))
    return out


if __name__ == '__main__':
    T = float(sys.argv[1]); cls = int(sys.argv[2]) if len(sys.argv) > 2 else 1; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < T:
        k += 1
        p = [int(rng.integers(800, 1450)), int(rng.integers(80, 860))]
        lay = json.loads(json.dumps(BASE)); lay['planets'] = [dict(cls=cls, p=p)]
        res = score(lay)
        if res:
            res.sort(key=lambda r: -r[0])
            print(json.dumps(dict(p=p, cls=cls, n=len(res), top=res[:6])), flush=True)
    print('tried', k, time.time() - t0)
