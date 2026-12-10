# T99 Stage 57(렌즈 속 밀기 시작 + 화염 행성, 정지 배치, L 0) 배치 탐색. sim23(렌즈는 물리 0).
#  배치 = 출발 + 화염 행성(ab fire) + (TWO=1이면) 보통 행성 하나. 계획 = A(출발 뒤 밀기 시작) × N(길이).
#  핵심: 방치 궤적이 화염 열 영역(몸체+80)에 들어가는 프레임 h0 ≈ WIN 창의 시작(열 게이지가 오르면 밀기).
#  Goal 칸(24px) 조건: 방치·중력 끔·꾹(N=F) 못 닿음, WIN(연료 70%+) A 창 [amin, amax], amin ≥ AMIN, |amin - h0| ≤ HTOL,
#  창 폭 ≥ WMIN, 늦게 밀기(amax 뒤)가 실패, 화염 능력 끔이면 늦은 쪽 WIN이 생김(화염이 판단 하나를 맡음), N 양쪽 막힘.
#  출력 = (점수, amin, amax, h0, W, 늦은쪽 off WIN, 칸 x, y), lay.   사용: python t99g.py <seed> <초>
import sys, os, time, numpy as np, sim23 as S
from scipy.ndimage import binary_dilation
CELL = 24; AS = np.arange(0, 181, 3)
AMIN = int(os.environ.get('AMIN', 24)); HTOL = int(os.environ.get('HTOL', 8)); WMIN = int(os.environ.get('WMIN', 9)); TWO = int(os.environ.get('TWO', 0)); LROWS = int(os.environ.get('LROWS', 3))
HM = 80.0
def cells(lay, lens, maxf=1500, **kw):
    AA, NN = np.meshgrid(AS, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    o = S.run(lay, A, A+N, L=0, maxf=maxf, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
    H = np.zeros((648//CELL+1, 1152//CELL+1, len(A)), bool)
    gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
    m = alive & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
    fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], si] = True
    return H, A, N, o, X, Y
ORB = int(os.environ.get('ORB', 1))
def gen_orb(rng):
    while True:
        cp = int(rng.choice([0, 1, 2])); pp = rng.uniform([380, 200], [800, 450]); bp, Rp, st = S.PLANET[cp][:3]
        r0 = rng.uniform(bp + HM + 30, Rp*0.95); th = rng.uniform(0, 2*np.pi)
        sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)])
        if not (60 < sx < 1090 and 60 < sy < 590): continue
        vc = np.sqrt(st / r0); sp = vc*rng.uniform(0.55, 1.0); dirn = rng.choice([-1, 1]); tilt = rng.uniform(-0.5, 0.3)
        t = np.array([-np.sin(th), np.cos(th)])*dirn; rad = np.array([np.cos(th), np.sin(th)])
        v = (t*np.cos(tilt) + rad*np.sin(tilt))*sp
        if not (60 < sp < 260): continue
        return dict(ship=(round(sx), round(sy)), v0=(round(v[0]), round(v[1])), fuel=float(rng.choice([0.6, 0.8, 1.0, 1.2])),
                    planets=[dict(p=(round(pp[0]), round(pp[1])), cls=cp, ab='fire')])
def gen(rng):
    if ORB: return gen_orb(rng)
    while True:
        cp = int(rng.choice([0, 1, 2])); pp = rng.uniform([300, 150], [850, 500]); bp, Rp = S.PLANET[cp][:2]
        sx, sy = rng.uniform([60, 60], [500, 590]); u = pp - (sx, sy); d = np.hypot(*u)
        if d < Rp + 60: continue
        perp = np.array([-u[1], u[0]])/d * rng.choice([-1, 1]); tgt = pp + perp*(bp+HM)*rng.uniform(0.6, 1.4)
        v = tgt-(sx, sy); s = rng.uniform(100, 220); vx, vy = v/np.hypot(*v)*s
        lay = dict(ship=(round(sx), round(sy)), v0=(round(vx), round(vy)), fuel=float(rng.choice([0.6, 0.8, 1.0, 1.2])),
                   planets=[dict(p=(round(pp[0]), round(pp[1])), cls=cp, ab='fire')])
        if TWO:
            c2 = int(rng.choice([0, 1, 2])); q = rng.uniform([200, 100], [1000, 560])
            if np.hypot(*(q-pp)) < S.PLANET[c2][1] + Rp - 40 or np.hypot(*(q-(sx, sy))) < S.PLANET[c2][0] + 120: continue
            lay['planets'].append(dict(p=(round(q[0]), round(q[1])), cls=c2))
        return lay
def score(lay, top=3):
    idle = S.run(lay, [0], [0], L=0, maxf=1500, trace=True)
    if idle['res'][0] in (0, 1): return []
    p0 = lay['planets'][0]; b0 = S.PLANET[p0['cls']][0]
    IX = np.array([t[0][0] for t in idle['tr']]); IY = np.array([t[1][0] for t in idle['tr']])
    inh = np.nonzero(np.hypot(IX-p0['p'][0], IY-p0['p'][1]) < b0 + HM)[0]
    if len(inh) == 0: return []
    h0 = int(inh[0])
    if h0 < AMIN - HTOL: return []
    F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1, 2)
    Hn, A, N, o, X, Y = cells(lay, lens)
    Hg = cells(lay, lens, grav=False)[0]; Hf, _, _, of, _, _ = cells(lay, lens, ability_on=False)
    Hi = cells(lay, np.array([0]))[0]
    okf = o['used'] >= 0.7; low = o['used'] < 0.7
    oo = binary_dilation(Hg.any(2) | Hi.any(2), iterations=2)
    ys, xs = np.mgrid[0:oo.shape[0], 0:oo.shape[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588)
    for p in lay['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > S.PLANET[p["cls"]][0] + 60
    ok &= np.hypot(xs-lay['ship'][0], ys-lay["ship"][1]) > 140
    out = []
    for gy, gx in zip(*np.nonzero(~oo & ok)):
        h = Hn[gy, gx]; W = h & okf & (N < F) & (N > 0)
        if W.sum() < 8 or (h & low).sum() > W.sum()*0.2 or (h & (N >= F)).sum() > 0: continue
        wa = np.unique(A[W]); amin, amax = int(wa.min()), int(wa.max())
        if amin < AMIN or abs(amin - h0) > HTOL or amax - amin < WMIN: continue
        if len(wa) < (amax-amin)//3 * 0.7: continue  # 창에 구멍 많음
        late = A > amax + 4
        if (h & late).sum() > 0: continue
        Wf = Hf[gy, gx] & (of['used'] >= 0.7) & (N < F) & (N > 0)
        fl = np.unique(A[Wf & (A > amax)])  # 화염을 끄면 더 늦게 밀어도 WIN인 줄
        offl = len(fl)
        if offl < LROWS: continue  # 화염이 늦은 쪽 끝을 정하지 않음
        if (Wf & (A < amin)).sum() > 0: continue  # 이른 쪽 끝은 화염과 무관해야
        sc = min(int(W.sum()), (amax-amin)*2) + min(offl, 8)*3
        out.append((sc, amin, amax, h0, int(W.sum()), offl, int(gx*CELL), int(gy*CELL)))
    out.sort(reverse=True)
    return out[:top]
def verify(lay, G):
    # 1프레임 표(실제 Goal r26). 반환 (점수, a0, a1, 화염 끔 a1, WIN, 꾹 WIN) 또는 None
    lay = dict(lay, G=G); F = int(round(lay['fuel']*60)); As = np.arange(0, 181); lens = np.arange(0, F+1)
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    o = S.run(lay, A, A+N, L=0, maxf=1500); of = S.run(lay, A, A+N, L=0, maxf=1500, ability_on=False)
    W = (o['res'] == 1) & (o['used'] >= 0.7); Wf = (of['res'] == 1) & (of['used'] >= 0.7)
    if not W.any() or (W & (N >= F)).any(): return None
    if ((o['res'] == 1) & (o['used'] < 0.7)).sum() > W.sum()*0.3: return None
    rows = np.unique(A[W]); a0, a1 = int(rows.min()), int(rows.max())
    if a0 < AMIN or a1 - a0 < WMIN or len(rows) < (a1-a0+1)*0.8: return None
    if (Wf & (A < a0 - 2)).any(): return None
    rf = np.unique(A[Wf]); f1 = int(rf.max())
    if f1 - a1 < 3*LROWS: return None
    return (min(a1-a0, 30) + min(f1-a1, 30), a0, a1, f1, int(W.sum()), int(Wf.sum()))
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay); k += 1
        best = None
        for c in s:
            v = verify(lay, (c[6], c[7]))
            if v and (best is None or v[0] > best[0]): best = v + ((c[6], c[7]),)
        if best: res.append((best[0], best, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:6]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
