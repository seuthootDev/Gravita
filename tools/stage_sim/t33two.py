# T33 두 구간 배치 탐색: 화염 곁 묶인 출발(열) + 탈출 길에 얼음(서리). 연료를 나눠 "화염에서 한 번, 서리에서 한 번" 미는 계획만 닿는 칸.
#  계획 = 구간1 (A1, N1) + 구간2 (A2, F-N1). N1 = F(처음에 다 씀)는 얼음 끔에서만, N1 = 0(나중에 다 씀)은 화염 끔에서만 닿아야 한다.
#  점수 = min(두 구간 WIN 수, 처음에 다 씀이 얼음 끔에서만 닿는 수×3, 나중에 다 씀이 화염 끔에서만 닿는 수×3), 한 구간 WIN(둘 다 켬)이 있으면 깎는다.
# 사용: python t33two.py <seed> <seconds> [mode]
import sys, time, numpy as np, sim12 as S, t33r as R
from scipy.ndimage import binary_dilation
CELL = 24
def plans(F):
    out = []
    for a1 in range(0, 61, 6):
        for n1 in range(0, F+1, 3):
            if n1 == F: out.append((a1, n1, 0, 0)); continue
            for a2 in range(a1+n1+12, a1+n1+240, 12): out.append((a1, n1, a2, F-n1))
    for a2 in range(12, 300, 8): out.append((0, 0, a2, F))  # 나중에 다 씀
    return np.array(out)
def cells(lay, P, maxf=1300, **kw):
    o = S.run(lay, P[:, 0], P[:, 0]+P[:, 1], L=0, A2=P[:, 2], B2=P[:, 2]+P[:, 3], maxf=maxf, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
    H = np.zeros((648//CELL+1, 1152//CELL+1, len(P)), bool)
    gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
    m = alive & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
    fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], si] = True
    return H, o
def score(lay, top=3):
    idle = S.run(lay, [0], [0], L=0, maxf=1500)
    if idle['res'][0] != 8: return []
    F = int(round(lay['fuel']*60)); P = plans(F)
    two = (P[:, 1] >= 6) & (P[:, 3] >= 6); early = P[:, 1] == F; late = P[:, 1] == 0
    Hn, o = cells(lay, P); Hi, _ = cells(R.strip(lay, 'ice'), P); Hf, _ = cells(R.strip(lay, 'fire'), P)
    Hg, _ = cells(lay, P, grav=False)
    oo = binary_dilation(Hg.any(2), iterations=2)
    ys, xs = np.mgrid[0:oo.shape[0], 0:oo.shape[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 140)) & ~((xs > 660) & (ys > 440))
    for p in lay['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > S.PLANET[p['cls']][0] + 110
    out = []
    for gy, gx in zip(*np.nonzero(~oo & ok)):
        h = Hn[gy, gx]; W2 = int((h & two).sum())
        if W2 < 6: continue
        single = int((h & (early | late)).sum())
        ei = int((Hi[gy, gx] & ~h & early).sum()); lf = int((Hf[gy, gx] & ~h & late).sum())
        out.append((min(W2, 3*ei, 3*lf) - 3*single, W2, single, ei, lf, int(gx*CELL), int(gy*CELL)))
    out.sort(reverse=True)
    return out[:top]
if __name__ == '__main__' and sys.argv[1] != 'eval':
    R.MODE = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = R.gen(rng); lay['fuel'] = float(rng.choice([0.6, 0.8, 1.0])); s = score(lay); k += 1
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:4]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
def evaluate(lay, a1max=60, a1st=3, a2st=6, a2span=240):
    """Goal 넣고 정밀: 두 구간 WIN, 한 구간(처음 다/나중 다) 결과, 능력 끔 비교. 반환 (요약, P, o, oi, of)."""
    F = int(round(lay['fuel']*60)); out = []
    for a1 in range(0, a1max+1, a1st):
        for n1 in range(0, F+1):
            if n1 == F: out.append((a1, n1, 0, 0)); continue
            for a2 in range(a1+n1+a2st, a1+n1+a2span, a2st): out.append((a1, n1, a2, F-n1))
    for a2 in range(0, 400, 2): out.append((0, 0, a2, F))
    P = np.array(out)
    run = lambda l, **kw: S.run(l, P[:, 0], P[:, 0]+P[:, 1], L=0, A2=P[:, 2], B2=P[:, 2]+P[:, 3], maxf=1800, **kw)
    o = run(lay); oi = run(R.strip(lay, 'ice')); of = run(R.strip(lay, 'fire')); og = run(lay, grav=False)
    W = o['res'] == 1; two = (P[:, 1] >= 1) & (P[:, 3] >= 1); early = P[:, 1] == F; late = P[:, 1] == 0
    s = dict(two_win=int((W & two).sum()), early_win=int((W & early).sum()), late_win=int((W & late).sum()),
             early_iceoff=int(((oi['res'] == 1) & early).sum()), late_fireoff=int(((of['res'] == 1) & late).sum()),
             iceoff_only=int(((oi['res'] == 1) & ~W).sum()), fireoff_only=int(((of['res'] == 1) & ~W).sum()), grav_off=int((og['res'] == 1).sum()),
             low=int((W & (o['used'] < 0.7)).sum()), idle=int(S.run(lay, [0], [0], maxf=1800)['res'][0]))
    return s, P, o, oi, of
if __name__ == '__main__' and sys.argv[1] == 'eval':
    lay = eval(sys.argv[2]); t0 = time.time(); s, P, o, oi, of = evaluate(lay); print(s, 'time', round(time.time()-t0, 1))
    W = o['res'] == 1; F = int(round(lay['fuel']*60))
    for a1 in sorted(set(P[W & (P[:, 1] >= 1) & (P[:, 3] >= 1), 0].tolist())):
        m = W & (P[:, 0] == a1) & (P[:, 3] >= 1) & (P[:, 1] >= 1)
        n1s = sorted(set(P[m, 1].tolist())); print('A1=%2d N1 %s..%s (%d)  A2-(A1+N1) %s..%s  wins %d  heat %.2f used %.2f..%.2f got %d' % (
            a1, n1s[0], n1s[-1], len(n1s), int((P[m, 2]-P[m, 0]-P[m, 1]).min()), int((P[m, 2]-P[m, 0]-P[m, 1]).max()), int(m.sum()),
            float(o['peak_heat'][m].max()), float(o['used'][m].min()), float(o['used'][m].max()), int(o['got'][m].sum())))
    for nm, m in (('early', P[:, 1] == F), ('late', P[:, 1] == 0)):
        print(nm, 'on', np.bincount(o['res'][m], minlength=9), 'ice-off', np.bincount(oi['res'][m], minlength=9), 'fire-off', np.bincount(of['res'][m], minlength=9))
