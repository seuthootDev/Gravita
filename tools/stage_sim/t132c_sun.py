# T132c 태양 자리 탐색: 요정 궤도에서 떠난 길(N0·a·N1)이 태양을 dmin 108~148로 스치고 살아 나가는 다발
import numpy as np, sim33, itertools, sys
P = (300, 420)
def base(S):
    return dict(ship=(300, 205), v0=(80, 0), wb=(0, 0, 1440, 756), fuel=1.0, margin=0, vmax=600.,
                planets=[dict(p=P, cls=1, ab='sprite', fan=-90)], sun=[dict(p=S, period=0, on=1.2)])
G = np.array([(n0, a, n1) for n0 in range(14, 31, 2) for a in range(190, 290, 4) for n1 in range(12, 61, 4)])
def evalS(S, maxf=900):
    r = sim33.run(base(S), 0*G[:, 0], G[:, 0], A2=G[:, 1], B2=G[:, 1]+G[:, 2], maxf=maxf, trace=True)
    tr = r['tr']; X = np.array([t[0] for t in tr]); Y = np.array([t[1] for t in tr])
    d = np.hypot(X-S[0], Y-S[1]); dmin = d.min(0); im = d.argmin(0)
    ok = (dmin > 108) & (dmin < 148)
    # 태양을 지나 90프레임 뒤 자리·방향
    out = []
    for k in np.where(ok)[0]:
        f = min(im[k]+90, len(tr)-1)
        if r['res'][k] != 0 and r['fr'][k] <= f: continue
        out.append((k, X[f, k], Y[f, k], np.degrees(np.arctan2(tr[f][3][k], tr[f][2][k]))))
    return r, out
if __name__ == '__main__':
    best = []
    for sx in range(820, 1101, 40):
        for sy in range(220, 601, 40):
            r, out = evalS((sx, sy))
            if not out: continue
            o = np.array([(x, y, a) for _, x, y, a in out])
            inmap = (o[:, 0] > 40) & (o[:, 0] < 1400) & (o[:, 1] > 40) & (o[:, 1] < 716)
            best.append((int(inmap.sum()), sx, sy, np.round(np.percentile(o[inmap], [10, 50, 90], axis=0)).tolist() if inmap.any() else None))
    best.sort(key=lambda b: -b[0])
    for b in best[:12]: print(b)
