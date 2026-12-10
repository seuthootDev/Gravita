# T98 Stage 56(렌즈 입문 + 반사판, 정지 배치, L 0) 배치 탐색. sim23(렌즈는 물리 0이라 시뮬에 없음).
#  배치 = 출발 + 보통 행성 하나 + 반사판(반사판 없는 궤적 위 한 점). 계획 = A(출발 뒤 밀기 시작) × N(길이).
#  Goal 칸(24px) 조건: 방치·반사판 끔·중력 끔으로 못 닿음(2칸 팽창), WIN(연료 70%+)이 A 여러 줄,
#  A 줄마다 N이 양쪽으로 막힘(손 떼기가 판단: 꾹·짧게 = 실패), **손 뗀 자리(A+N 프레임 위치)가 한 덩이(r90 ≤ RMAX)** = 렌즈 자리,
#  밀기 시작 자리는 덩이에서 멀다(렌즈 안 판단 하나). 출력 = (점수, nA, W, r90, 덩이 중심, 시작-덩이 최소 거리, 칸 x, y), lay.
#  사용: python t98g.py <seed> <초>   (env RMAX 기본 80)
import sys, os, time, numpy as np, sim23 as S
from scipy.ndimage import binary_dilation
CELL = 24; AS = np.arange(0, 151, 6); RMAX = float(os.environ.get('RMAX', 80)); AMIN = int(os.environ.get('AMIN', 18)); TWO = int(os.environ.get('TWO', 0)); AMAXW = int(os.environ.get('AMAXW', 999))
def cells(lay, lens, maxf=1200, **kw):
    AA, NN = np.meshgrid(AS, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    o = S.run(lay, A, A+N, L=0, maxf=maxf, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
    H = np.zeros((648//CELL+1, 1152//CELL+1, len(A)), bool)
    gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
    m = alive & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
    fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], si] = True
    return H, A, N, o, X, Y
def gen(rng):
    while True:
        cp = int(rng.choice([0, 1, 2])); pp = rng.uniform([300, 160], [880, 480]); bp, Rp = S.PLANET[cp][:2]
        sx, sy = rng.uniform([60, 80], [420, 580]); u = pp - (sx, sy); d = np.hypot(*u)
        if d < Rp + 40: continue
        perp = np.array([-u[1], u[0]])/d * rng.choice([-1, 1]); tgt = pp + perp*bp*rng.uniform(1.2, 3.0)
        v = tgt-(sx, sy); s = rng.uniform(90, 220); vx, vy = v/np.hypot(*v)*s
        lay = dict(ship=(round(sx), round(sy)), v0=(round(vx), round(vy)), fuel=float(rng.choice([0.5, 0.7, 0.9, 1.2])),
                   planets=[dict(p=(round(pp[0]), round(pp[1])), cls=cp)])
        F = int(round(lay['fuel']*60)); A = rng.integers(0, 120, 12); N = rng.integers(F//3, F+1, 12)
        o = S.run(lay, A, A+N, L=0, maxf=900, trace=True)
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); j = int(rng.integers(12))
        end = int(o['fr'][j]) - 2 if o['fr'][j] > 0 else len(X) - 1
        if end < 80: continue
        fi = int(rng.integers(60, end)); op = np.array([X[fi, j], Y[fi, j]])
        if not (100 < op[0] < 1050 and 90 < op[1] < 560): continue
        if np.hypot(*(op-pp)) < bp + 50: continue
        lay['refl'] = [dict(p=(round(op[0]), round(op[1])), ang=round(float(rng.uniform(0, np.pi)), 2), len=float(rng.choice([160, 200])))]
        if TWO:  # 반사판 뒤 길 옆에 둘째 행성(속도 = 손 뗀 때가 휨을 정함)
            o = S.run(lay, A, A+N, L=0, maxf=900, trace=True)
            if o['bounce_f'][j] < 0: continue
            X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); b = int(o['bounce_f'][j])
            end = int(o['fr'][j]) - 2 if o['fr'][j] > 0 else len(X) - 1
            if end < b + 40: continue
            k2 = int(rng.integers(b + 25, end)); q = np.array([X[k2, j], Y[k2, j]]); dv = np.array([X[k2, j]-X[k2-1, j], Y[k2, j]-Y[k2-1, j]])
            dv = dv/ (np.hypot(*dv)+1e-9); c2 = int(rng.choice([0, 1, 2])); b2 = S.PLANET[c2][0]
            q2 = q + np.array([-dv[1], dv[0]])*rng.choice([-1, 1])*b2*rng.uniform(1.3, 2.5)
            if not (120 < q2[0] < 1030 and 110 < q2[1] < 540): continue
            if np.hypot(*(q2-pp)) < S.PLANET[c2][1] + Rp: continue
            lay['planets'].append(dict(p=(round(q2[0]), round(q2[1])), cls=c2))
        return lay
def score(lay, top=3):
    idle = S.run(lay, [0], [0], L=0, maxf=1500)
    if idle['res'][0] in (0, 1): return []
    F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1, 2)
    Hn, A, N, o, X, Y = cells(lay, lens)
    Ho = cells(lay, lens, refl_on=False)[0]; Hg = cells(lay, lens, grav=False)[0]
    Hi = cells(lay, np.array([0]))[0]
    okf = o['used'] >= 0.7; low = o['used'] < 0.7
    oo = binary_dilation(Hg.any(2) | Hi.any(2), iterations=2)
    ys, xs = np.mgrid[0:oo.shape[0], 0:oo.shape[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588)
    for p in lay['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > S.PLANET[p['cls']][0] + 90
    rel = np.minimum(A+N, len(X)-1); RX = X[rel, np.arange(len(A))]; RY = Y[rel, np.arange(len(A))]
    st = np.minimum(A, len(X)-1); SX = X[st, np.arange(len(A))]; SY = Y[st, np.arange(len(A))]
    out = []
    for gy, gx in zip(*np.nonzero(~oo & ok)):
        h = Hn[gy, gx]; W = h & okf & (N < F) & (N > 0)
        if W.sum() < 8 or (h & low).sum() > W.sum()*0.2 or (h & (N >= F)).sum() > 0: continue
        if Ho[gy, gx].sum() > W.sum()*0.1: continue
        if ((o['bounce_f'][W] <= (A+N)[W])).mean() > 0.1: continue  # 손 뗀 뒤 반사판
        WE = W & (A <= 30)
        if WE.sum() < 4: continue
        cx, cy = RX[WE].mean(), RY[WE].mean(); dr = np.hypot(RX[WE]-cx, RY[WE]-cy); r90 = float(np.percentile(dr, 90))
        if r90 > RMAX: continue
        sd = float(np.hypot(SX[WE]-cx, SY[WE]-cy).min())
        nA = len(set(A[W].tolist())); amin = int(A[W].min())
        if amin < AMIN or int(A[W].max()) > AMAXW: continue
        nw = int(WE.sum()); sc = min(int(W.sum()), nA*4, nw*3) * (1 if sd > 110 else 0.5)
        out.append((sc, amin, nA, int(W.sum()), round(r90), (round(cx), round(cy)), round(sd), int(gx*CELL), int(gy*CELL)))
    out.sort(reverse=True)
    return out[:top]
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay); k += 1
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:5]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
