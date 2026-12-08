# T50 배치 탐색 2판: t50r.gen 배치 + 12px 칸 래스터(좋음 = 반경 3칸 원판 팽창 ≈ Goal 닿음 44, 나쁨 = 4칸).
#  계획 = (A1 0..180 step 12) × (N1 0.2F..0.8F step 6) × (튕김 뒤 d 0..147 step 3, 남은 연료 끝까지 꾹).
#  칸 점수 = d 창이 9프레임 이상(연속 3칸)인 (A1, N1) 쌍 수. 나쁨 = 한 번 밀기·서리 끔·반사판 끔·P1 제거·F 제거.
#  사용: python t50s.py <seed> <seconds>
import sys, time, numpy as np, sim12 as S
from scipy.ndimage import binary_dilation
from t50r import gen, hidden, WB
MAXF = 1800; C = 12
GY, GX = WB[3]//C+1, WB[2]//C+1


def disc(r):
    k = np.arange(-r, r+1); return (k[:, None]**2 + k[None, :]**2) <= r*r


def ras(lay, A, B, A2, B2, dil, **kw):
    H = np.zeros((GY, GX, len(A)), bool)
    for s in range(0, len(A), 2500):
        sl = slice(s, s+2500)
        o = S.run(dict(lay, G=None), A[sl], B[sl], A2=A2[sl], B2=B2[sl], maxf=MAXF, trace=True, **kw)
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
        end = np.where(o['fr'] > 0, o['fr']-1, len(X)); al = np.arange(len(X))[:, None] < end[None, :]
        gx = np.round(X/C).astype(int); gy = np.round(Y/C).astype(int)
        m = al & (gx >= 0) & (gx < GX) & (gy >= 0) & (gy < GY); fi, si = np.nonzero(m)
        H[gy[fi, si], gx[fi, si], s+si] = True
    return binary_dilation(H, structure=disc(dil)[:, :, None])


def rows(lay):
    F = int(round(lay['fuel']*60)); A1 = np.arange(0, 181, 12); N1 = np.arange(int(F*0.2), int(F*0.8)+1, 6)
    AA, NN = np.meshgrid(A1, N1, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    bf = S.run(lay, A, A+N, maxf=MAXF)['bounce_f']; ok = bf >= 0
    ds = np.arange(0, 150, 3)
    R = np.array([(a, a+n, b+d, b+d+F-n, d, i) for i, (a, n, b) in enumerate(zip(A[ok], N[ok], bf[ok])) for d in ds])
    return R, F


def score(lay, top=3, need=4):
    R, F = rows(lay)
    if len(R) == 0 or R[:, 5].max() < 8: return []
    P1, Fp = lay['planets']; bF = S.PLANET[Fp['cls']][0]
    ys, xs = np.mgrid[0:GY, 0:GX] * C
    ok = (xs >= 60) & (xs <= WB[2]-60) & (ys >= 60) & (ys <= WB[3]-60) & (np.hypot(xs-Fp['p'][0], ys-Fp['p'][1]) > bF+40)
    ok &= np.hypot(xs-P1['p'][0], ys-P1['p'][1]) > S.PLANET[P1['cls']][1]
    ok &= ~np.vectorize(hidden)(xs, ys)
    AA, NN = np.meshgrid(np.arange(0, 240, 4), np.arange(0, F+1, 3), indexing='ij'); z = np.zeros(AA.size, int)
    bad = ras(lay, AA.ravel(), AA.ravel()+NN.ravel(), z, z, 4).any(2)
    a, b, a2, b2 = R[:, 0], R[:, 1], R[:, 2], R[:, 3]
    for l, kw in ((lay, dict(refl_on=False)), (dict(lay, planets=[P1]), {}), (lay, dict(ability_on=False)), (dict(lay, planets=[Fp]), {})):
        if not (ok & ~bad).any(): return []
        bad |= ras(l, a, b, a2, b2, 4, **kw).any(2)
    ok &= ~bad
    if not ok.any(): return []
    H = ras(lay, a, b, a2, b2, 3)
    nd = 50; npair = R[:, 5].max()+1
    out = []
    for gy, gx in zip(*np.nonzero(ok & H.any(2))):
        h = H[gy, gx]; good = 0; As = set()
        for i in set(R[h, 5].tolist()):
            w = h[R[:, 5] == i].astype(int)
            run = mx = 0
            for v in w: run = run+1 if v else 0; mx = max(mx, run)
            if mx >= 3: good += 1; As.add(int(R[R[:, 5] == i][0, 0]))
        if good >= need: out.append((good, len(As), int(gx*C), int(gy*C)))
    out.sort(reverse=True); return out[:top]


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay); k += 1
        if s: res.append((s[0], s, lay)); print('HIT', s[0], lay, flush=True)
    res.sort(key=lambda r: r[0], reverse=True)
    for r in res[:3]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
