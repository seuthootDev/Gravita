# T50 Stage 27 배치 탐색(큰 맵 1728x756): 출발 + 보통 행성 P1 + 반사판 + 얼음 행성 F 무작위.
#  계획 = 첫 추진 (A1, N1 < 연료) → 튕김(bounce_f) + d 뒤 남은 연료 끝까지 꾹. 좋은 Goal 칸 = 계획이 여러 A1·d로 지나고,
#  방치·한 번 밀기·서리 끔·반사판 끔·P1 제거·F 제거로는 못 지남. HUD·출발 패널 가림 칸과 F 몸체 곁은 뺀다.
#  사용: python t50r.py <seed> <seconds>
import sys, time, numpy as np, sim12 as S
from t49lib import run_r, CELL
WB = (0, 0, 1728, 756); MAXF = 1800
Z = min(1152/WB[2], 648/WB[3]); CX, CY = WB[2]/2, WB[3]/2


def screen(x, y): return (x-CX)*Z+576, (y-CY)*Z+324


def hidden(x, y):  # 전체 보기에서 HUD(왼쪽 위)·아이템 바+출발 패널(오른쪽 아래)에 가림
    sx, sy = screen(x, y); return (sx < 380 and sy < 110) or (sx > 670 and sy > 470)


def tr1(lay, A, N, **kw):
    o = S.run(lay, [A], [A+N], maxf=MAXF, trace=True, **kw)
    X = np.array([t[0][0] for t in o['tr']]); Y = np.array([t[1][0] for t in o['tr']])
    VX = np.array([t[2][0] for t in o['tr']]); VY = np.array([t[3][0] for t in o['tr']])
    e = o['fr'][0]-1 if o['fr'][0] > 0 else len(X)
    return o, X[:e], Y[:e], VX[:e], VY[:e]


def gen(rng):
    while True:
        sx = rng.uniform(100, 380); sy = rng.uniform(200, 640)
        if hidden(sx, sy): continue
        c1 = int(rng.choice([1, 2])); b1, R1 = S.PLANET[c1][:2]
        px = rng.uniform(480, 820); py = rng.uniform(180, 580)
        d0 = np.hypot(px-sx, py-sy)
        if d0 < R1 + 40: continue
        u = np.array([px-sx, py-sy])/d0; perp = np.array([-u[1], u[0]])*rng.choice([-1, 1])
        tgt = np.array([px, py]) + perp*b1*rng.uniform(1.0, 3.0)
        vmax = float(rng.choice([180, 200, 220, 250])); sp = vmax*rng.uniform(0.4, 0.65)
        v = tgt - (sx, sy); v = v/np.hypot(*v)*sp
        nsat = (vmax-sp)/S.TH  # 상한까지 미는 초
        fuel = round(float(nsat*rng.uniform(2.0, 2.6)), 2); F = int(round(fuel*60))
        lay = dict(ship=(round(sx), round(sy)), v0=(round(v[0]), round(v[1])), fuel=fuel, wb=WB, vmax=vmax,
                   planets=[dict(p=(round(px), round(py)), cls=c1)], refl=[], margin=160)
        o, X, Y, VX, VY = tr1(lay, 40, F//2)
        d = np.hypot(X-px, Y-py); k = np.nonzero((d > R1+30) & (np.arange(len(X)) > 60) & (X > 40) & (X < WB[2]-40) & (Y > 40) & (Y < WB[3]-40))[0]
        if len(k) < 10: continue
        k = int(rng.choice(k[:min(len(k), 120)]))
        va = np.arctan2(VY[k], VX[k]); ang = va + rng.choice([-1, 1])*rng.uniform(0.35, 1.2)
        L = float(rng.choice([140, 180, 220]))
        lay['refl'] = [dict(p=(round(X[k]), round(Y[k])), ang=round(float(ang), 2), len=L)]
        o, X, Y, VX, VY = tr1(lay, 40, F//2)
        bf = int(o['bounce_f'][0])
        if bf < 0 or len(X) < bf+40: continue
        c2 = int(rng.choice([0, 1])); b2, R2 = S.PLANET[c2][:2]
        j = int(rng.integers(bf+20, min(len(X), bf+300)))
        vv = np.array([VX[j], VY[j]]); vv /= np.hypot(*vv) + 1e-9; sg = rng.choice([-1, 1])
        off = (b2 + S.FROST_MARGIN)*rng.uniform(0.75, 1.5)
        fx = X[j] - vv[1]*sg*off; fy = Y[j] + vv[0]*sg*off
        if not (100 < fx < WB[2]-100 and 90 < fy < WB[3]-90): continue
        if np.hypot(fx-px, fy-py) < R1 + R2 + 10: continue
        rp = lay['refl'][0]['p']
        if np.hypot(fx-rp[0], fy-rp[1]) < R2 + L/2 + 10 or np.hypot(px-rp[0], py-rp[1]) < R1 + 10: continue
        lay['planets'].append(dict(p=(round(fx), round(fy)), cls=c2, ab='ice'))
        return lay


def plans(lay):
    F = int(round(lay['fuel']*60)); A1 = np.arange(0, 180, 6); N1s = np.unique(np.round(F*np.array([0.3, 0.45, 0.6])).astype(int))
    AA, NN = np.meshgrid(A1, N1s, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    o = S.run(lay, A, A+N, maxf=MAXF); bf = o['bounce_f']; ok = bf >= 0
    A, N, bf = A[ok], N[ok], bf[ok]
    ds = np.arange(0, 150, 6)
    R = np.array([(a, a+n, b+d, b+d+(F-n), d) for a, n, b in zip(A, N, bf) for d in ds])
    return R


def hmap(lay, R, chunk=4000, **kw):
    H = None
    for s in range(0, len(R), chunk):
        r = R[s:s+chunk]
        _, h, _, _, _ = run_r(lay, r[:, 0], r[:, 1], A2=r[:, 2], B2=r[:, 3], maxf=MAXF, dil=2, **kw)
        H = h if H is None else np.concatenate([H, h], 2)
    return H


def score(lay, single, top=3):
    R = plans(lay)
    if len(R) < 60: return []
    Hn = hmap(lay, R)
    ys, xs = np.mgrid[0:Hn.shape[0], 0:Hn.shape[1]] * CELL
    P1, Fp = lay['planets']; bF = S.PLANET[Fp['cls']][0]
    nA = np.zeros(Hn.shape[:2], int)
    for a in np.unique(R[:, 0]): nA += Hn[:, :, R[:, 0] == a].any(2)
    ok = (xs >= 60) & (xs <= WB[2]-60) & (ys >= 60) & (ys <= WB[3]-60) & (np.hypot(xs-Fp['p'][0], ys-Fp['p'][1]) > bF+40)
    ok &= np.hypot(xs-P1['p'][0], ys-P1['p'][1]) > S.PLANET[P1['cls']][1]
    ok &= ~np.vectorize(hidden)(xs, ys) & (nA >= 6)
    if not ok.any(): return []
    bad = hmap(lay, single).any(2)
    for l, kw in ((lay, dict(ability_on=False)), (lay, dict(refl_on=False)), (dict(lay, planets=[Fp]), {}), (dict(lay, planets=[P1]), {})):
        if not (ok & ~bad).any(): return []
        bad |= hmap(l, R, **kw).any(2)
    out = []
    for gy, gx in zip(*np.nonzero(ok & ~bad)):
        h = Hn[gy, gx]
        out.append((int(nA[gy, gx]), len(set(R[h, 4].tolist())), int(h.sum()), int(gx*CELL), int(gy*CELL)))
    out.sort(reverse=True); return out[:top]


def singles(F):
    AA, NN = np.meshgrid(np.arange(0, 240, 4), np.arange(0, F+1, 3), indexing='ij')
    z = np.zeros(AA.size, int)
    return np.stack([AA.ravel(), AA.ravel()+NN.ravel(), z, z, z], 1)


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay, singles(int(round(lay['fuel']*60)))); k += 1
        if s: res.append((s[0], s, lay)); print('HIT', s[0], lay, flush=True)
    res.sort(key=lambda r: r[0], reverse=True)
    for r in res[:4]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
