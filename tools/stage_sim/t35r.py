# T35 Stage 20(단원 3 마무리: 화염 궤도를 빠져나와 서리로 제동) 배치 탐색. t34r 변형: 화염 행성 + 화염 곁 묶인 출발(방치 = 과열),
#  얼음 행성은 "얼음 없는 궤적" 위 화염을 지난 뒤의 한 점 옆에 둔다(서리 가장자리가 그 점에 걸리게).
#  점수 = min(WIN(연료 70% 이상), 얼음 켬에서만 닿는 WIN×2, (늦게 밀면 과열 3개 이상이어야), 창 A 칸×6). 얼음 끔 WIN 많으면 버림.
#  사용: python t35r.py <seed> <seconds> [17 = Stage 17 출발 회전·거울]
import sys, time, numpy as np, sim12 as S, t34r as R, t33r as Q
from scipy.ndimage import binary_dilation
def score(lay, top=3):
    idle = S.run(lay, [0], [0], L=0, maxf=1500)
    if idle['res'][0] in (0, 1): return []
    F = int(round(lay['fuel']*60)); lens = np.arange(0, int(F*1.3)+1, 3)
    Hn, A, N, o = R.cells(lay, lens)
    if idle['res'][0] != 8 or (o['res'] == 8).sum() < 6: return []  # 방치 = 과열(화염 궤도에 묶임)
    Hi, _, _, _ = R.cells(Q.strip(lay, 'ice'), lens); Hf, _, _, _ = R.cells(Q.strip(lay, 'fire'), lens)
    Hg, _, _, _ = R.cells(lay, lens, grav=False)
    okf = o['used'] >= 0.7; low = o['used'] < 0.7
    oo = binary_dilation(Hg.any(2), iterations=2)
    ys, xs = np.mgrid[0:oo.shape[0], 0:oo.shape[1]] * R.CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 140)) & ~((xs > 660) & (ys > 440))
    for p in lay['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > S.PLANET[p['cls']][0] + 110
    out = []
    for gy, gx in zip(*np.nonzero(~oo & ok)):
        h = Hn[gy, gx]; W = h & okf
        if W.sum() < 6 or (h & low).sum() > W.sum()*0.15: continue
        ioff = int(Hi[gy, gx].sum())
        if ioff > W.sum()*0.1: continue
        ion = int((W & ~Hi[gy, gx]).sum()); fo = int((Hf[gy, gx] & ~h).sum()); nA = len(set(A[W].tolist()))
        hl = int(((o['res'] == 8) & (A > A[W].max())).sum())  # 창보다 늦게 밀면 과열
        sc = min(int(W.sum()), 2*ion, nA*6) if hl >= 3 else 0
        out.append((sc, nA, int(W.sum()), ion, fo, ioff, int(idle['res'][0]), gx*R.CELL, gy*R.CELL))
    out.sort(reverse=True)
    return out[:top]
def gen(rng):
    while True:
        cf = int(rng.choice([1, 2])); pf = rng.uniform([260, 160], [900, 440]); bf, Rf = S.PLANET[cf][:2]
        if any(R.circ_rect(pf[0], pf[1], Rf, rc) for rc in R.UI): continue
        if MODE == 17:  # Stage 17 출발(화염 M 위 146, 접선 160)을 90도 회전·거울로만 바꿔 쓴다(물리 같음)
            cf = 1; bf, Rf = S.PLANET[1][:2]; k = int(rng.integers(4)); m = rng.choice([-1, 1])
            rel = np.array([0, -146.0]); vel = np.array([160.0*m, 0])
            Rm = np.array([[0, -1], [1, 0]]); 
            for _ in range(k): rel = Rm @ rel; vel = Rm @ vel
            sx, sy = pf + rel; vx, vy = vel
        else:
            th = rng.uniform(0, 2*np.pi); r0 = rng.uniform(bf+S.HEAT_MARGIN-20, Rf-10)  # 화염 곁 묶인 출발(열 영역 안팎)
            s = np.sqrt(S.PLANET[cf][2]/r0) * rng.uniform(0.6, 1.0) * rng.choice([-1, 1])
            sx, sy = pf + r0*np.array([np.cos(th), np.sin(th)]); vx, vy = -np.sin(th)*s, np.cos(th)*s
        if sx < 60 or sx > 1090 or sy < 50 or sy > 600 or (sx < 380 and sy < 140) or (sx > 680 and sy > 470): continue
        fu = [0.5, 0.6, 0.7, 0.8, 1.0] if MODE == 17 else [0.6, 0.8, 1.0, 1.2, 1.5]
        lay = dict(ship=(round(sx), round(sy)), v0=(round(vx), round(vy)), fuel=float(rng.choice(fu)),
                   planets=[dict(p=(round(pf[0]), round(pf[1])), cls=cf, ab='fire')])
        F = int(round(lay['fuel']*60)); A = rng.integers(0, 50 if MODE == 17 else 160, 12); N = rng.integers(F//2 if MODE == 17 else 0, F+1, 12)
        o = S.run(lay, A, A+N, L=0, maxf=900, trace=True)
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
        VX = np.array([t[2] for t in o['tr']]); VY = np.array([t[3] for t in o['tr']]); j = int(rng.integers(12))
        end = int(o['fr'][j]) - 2 if o['fr'][j] > 0 else len(X) - 1
        dpf = np.hypot(X[:end, j]-pf[0], Y[:end, j]-pf[1])
        if end < 60: continue
        dpf = np.hypot(X[:end, j]-pf[0], Y[:end, j]-pf[1]); far = np.nonzero(dpf > bf + S.HEAT_MARGIN + 60)[0]
        if len(far) < 30: continue  # 화염 궤도를 빠져나간 궤적만
        k0 = int(far[0]) - 20
        fi = int(rng.integers(k0 + 20, end)); p = np.array([X[fi, j], Y[fi, j]]); vv = np.array([VX[fi, j], VY[fi, j]])
        ci = int(rng.choice([0, 1, 2])); bi, Ri = S.PLANET[ci][:2]
        nrm = np.array([-vv[1], vv[0]])/max(np.hypot(*vv), 1e-6) * rng.choice([-1, 1])
        pi = p + nrm*(bi + S.FROST_MARGIN)*rng.uniform(0.5, 1.05)
        if not (120 < pi[0] < 1030 and 110 < pi[1] < 520): continue
        if np.hypot(*(pi-pf)) < bf+S.HEAT_MARGIN + bi+S.FROST_MARGIN + 30: continue
        if np.hypot(pi[0]-sx, pi[1]-sy) < bi + S.FROST_MARGIN + 10: continue
        if any(R.circ_rect(pi[0], pi[1], Ri, rc) for rc in R.UI): continue
        lay['planets'].append(dict(p=(round(pi[0]), round(pi[1])), cls=ci, ab='ice'))
        return lay
MODE = 0
if __name__ == '__main__':
    MODE = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay); k += 1
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:3]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
