# T33 배치 하나의 Goal 자리 지도(정밀): A(출발 뒤 미는 시작) × N(길이) 전부를 둘 다 켬/얼음 끔/화염 끔/중력 끔으로 돌리고
#  Goal 후보(12px 격자, 닿음 = 중심 거리 < 44)마다 WIN(연료 70% 이상)·저연료·얼음 끔에서만·화염 끔에서만·끝까지 꾹 WIN을 센다.
# 사용: python t33goal.py "<lay>" [Amax] [top]
import sys, numpy as np, sim12 as S, t33r as R
from scipy.ndimage import binary_dilation
C = 12
STRICT = False
def reach(lay, A, N, **kw):
    o = S.run(lay, A, A+N, L=0, maxf=1500, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
    H = np.zeros((648//C+1, 1152//C+1, len(A)), bool)
    gx = np.round(X/C).astype(int); gy = np.round(Y/C).astype(int)
    m = alive & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
    fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], si] = True
    r = int(44 // C); yy, xx = np.mgrid[-r:r+1, -r:r+1]; disk = (xx*xx+yy*yy) * C*C < 44*44
    return binary_dilation(H, structure=disk[:, :, None]), o
if __name__ == '__main__':
    STRICT = len(sys.argv) > 4
    lay = eval(sys.argv[1]); am = int(sys.argv[2]) if len(sys.argv) > 2 else 200; top = int(sys.argv[3]) if len(sys.argv) > 3 else 25
    F = int(round(lay['fuel']*60)); AA, NN = np.meshgrid(np.arange(0, am+1, 2), np.arange(0, F+1)); A = AA.ravel(); N = NN.ravel()
    Hn, o = reach(lay, A, N); Hi, _ = reach(R.strip(lay, 'ice'), A, N); Hf, _ = reach(R.strip(lay, 'fire'), A, N); Hg, _ = reach(lay, A, N, grav=False)
    ok70 = o['used'] >= 0.7; hold = N == F; out = []
    ys, xs = np.mgrid[0:Hn.shape[0], 0:Hn.shape[1]] * C
    for gy, gx in zip(*np.nonzero(Hn.any(2) & ~Hg.any(2))):
        x, y = xs[gy, gx], ys[gy, gx]
        if x < 50 or x > 1100 or y < 50 or y > 598 or (x < 380 and y < 140) or (x > 660 and y > 450): continue
        if any(np.hypot(x-p['p'][0], y-p['p'][1]) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']): continue
        h = Hn[gy, gx]; W = h & ok70
        if W.sum() < 20: continue
        io = int((Hi[gy, gx] & ~h).sum()); fo = int((Hf[gy, gx] & ~h).sum())
        aw = A[W]; lo = int((h & ~ok70).sum()); ha = int((W & hold).sum())
        out.append((min(int(W.sum()), io, fo) - 2*lo - 3*ha if STRICT else min(int(W.sum()), io, fo), int(W.sum()), int((h & ~ok70).sum()), io, fo, int((W & hold).sum()), (int(aw.min()), int(aw.max())), int(x), int(y)))
    out.sort(reverse=True)
    print('score W low ice_off_only fire_off_only holdall_W A_range x y')
    for r in out[:top]: print(r)
