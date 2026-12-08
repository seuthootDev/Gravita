# T49 Goal 자리 훑기(1프레임): 구간 1 (A, 끝까지 꾹) × 둘째 (충전 + d, 끝까지 꾹) 궤적을 12px 칸 래스터(3칸 팽창 ≈ Goal 닿음 44).
#  칸마다: WIN이 하나라도 있는 A 수, A마다 가장 긴 연속 d 창의 중앙값. 자기장 끔 조합이 닿는 칸은 뺀다.
#  사용: python t49sweep.py "<lay>" A0 A1 [dmax] [xmin]
import sys, numpy as np, sim12 as S
from scipy.ndimage import binary_dilation
lay = eval(sys.argv[1]); a0, a1 = int(sys.argv[2]), int(sys.argv[3]); dmax = int(sys.argv[4]) if len(sys.argv) > 4 else 80
xmin = int(sys.argv[5]) if len(sys.argv) > 5 else 1100
F = int(round(lay['fuel']*60)); C = 12; wb = lay['wb']
As = np.arange(a0, a1); o = S.run(lay, As, As+F, maxf=900); cf = o['charge_f']; As = As[cf >= 0]; cf = cf[cf >= 0]
ds = np.arange(0, dmax); AA, DD = np.meshgrid(As, ds, indexing='ij'); CF = np.repeat(cf, len(ds))
A = AA.ravel(); D = DD.ravel(); A2 = CF + D
def ras(A2=A2, **kw):
    H = np.zeros((wb[3]//C+1, wb[2]//C+1, len(A)), bool)
    for s in range(0, len(A), 3000):
        sl = slice(s, s+3000)
        r = S.run(dict(lay, G=None), A[sl], A[sl]+F, A2=A2[sl], B2=A2[sl]+F, maxf=1500, trace=True, **kw)
        X = np.array([t[0] for t in r['tr']]); Y = np.array([t[1] for t in r['tr']]); end = np.where(r['fr'] > 0, r['fr']-1, len(X))
        al = np.arange(len(X))[:, None] < end[None, :]
        gx = np.round(X/C).astype(int); gy = np.round(Y/C).astype(int)
        m = al & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0]); fi, si = np.nonzero(m)
        H[gy[fi, si], gx[fi, si], s+si] = True
    return binary_dilation(H, structure=np.ones((3, 3, 1), bool), iterations=3)
H = ras(); Hm = ras(ability_on=False).any(2) | ras(A2=A2*0+99999).any(2)  # 자기장 끔 · 둘째 추진 없음(= 정거장 끔)
Hr = H.reshape(H.shape[0], H.shape[1], len(As), len(ds))
nA = Hr.any(3).sum(2)
ys, xs = np.mgrid[0:H.shape[0], 0:H.shape[1]] * C
M = lay['planets'][1]; body = S.PLANET[M['cls']][0]
ok = ~Hm & (xs >= xmin) & (np.hypot(xs-M['p'][0], ys-M['p'][1]) > S.PLANET[M['cls']][1]) & (ys > 40) & (ys < wb[3]-40) & (xs < wb[2]-40)
out = []
for gy, gx in zip(*np.nonzero(ok & (nA > 0))):
    w = Hr[gy, gx]; best = []
    for i in range(len(As)):
        r = w[i].astype(int); 
        if r.any():
            run = mx = 0
            for v in r: run = run+1 if v else 0; mx = max(mx, run)
            best.append(mx)
    out.append((int(nA[gy, gx]), int(np.median(best)), int(gx*C), int(gy*C)))
out.sort(reverse=True)
print('A count', len(As))
for r in out[:20]: print(r)
