# T52 2판 배치 탐색: 출발 → 얼음 행성 I(서리가 속도를 깎아 붙잡힘 = 상태 수렴) → 궤도에서 밀어 나감 → 보통 행성 P가 휨 → Goal.
#  블랙홀 B는 근처 위험(영향권 안 겹침). 계획 = 첫 추진 (A1, N1) → 서리 영역에 처음 든 프레임 + d(0..300) 뒤 남은 연료 끝까지 꾹.
#  좋은 Goal 칸 = 여러 A1·d로 지나고, 한 번 밀기·서리 끔·I 제거·P 제거로는 못 지남(24px 칸). 사용: python t52s.py <seed> <seconds>
import sys, time, numpy as np, sim12 as S
from sim9 import BH
from t49lib import run_r, CELL
from t50r import hidden, singles, WB
MAXF = 1800


def frost_in(lay, A, N):
    I = lay['planets'][0]; z = S.PLANET[I['cls']][0] + S.FROST_MARGIN
    o = S.run(lay, A, A+N, maxf=MAXF, trace=True)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); T = len(X)
    alive = np.arange(T)[:, None] < np.where(o['fr'] > 0, o['fr']-1, T)[None, :]
    ins = (np.hypot(X-I['p'][0], Y-I['p'][1]) < z) & alive
    return np.where(ins.any(0), np.argmax(ins, 0), -1), o


def far(p, q, r): return np.hypot(p[0]-q[0], p[1]-q[1]) > r


def gen(rng):
    while True:
        sx = rng.uniform(100, 350); sy = rng.uniform(150, 610)
        if hidden(sx, sy): continue
        ci = int(rng.choice([0, 1])); bi, Ri = S.PLANET[ci][:2]
        ix = rng.uniform(sx+280, min(sx+650, 820)); iy = rng.uniform(150, 610)
        d0 = np.hypot(ix-sx, iy-sy); u = np.array([ix-sx, iy-sy])/d0; perp = np.array([-u[1], u[0]])*rng.choice([-1, 1])
        tgt = np.array([ix, iy]) + perp*rng.uniform(bi+60, bi+160)
        vmax = float(rng.choice([220, 250, 300])); sp = rng.uniform(90, 180)
        v = tgt - (sx, sy); v = v/np.hypot(*v)*sp
        fuel = float(rng.choice([1.2, 1.5, 1.8])); F = int(round(fuel*60))
        lay = dict(ship=(round(sx), round(sy)), v0=(round(v[0]), round(v[1])), fuel=fuel, wb=WB, vmax=vmax,
                   planets=[dict(p=(round(ix), round(iy)), cls=ci, ab='ice')], bh=[], margin=160)
        A6 = np.array([0, 0, 40, 40, 80, 80]); N6 = np.array([F//4, F//2]*3)
        fi, o = frost_in(lay, A6, N6)
        if ((fi >= 0) & ((o['fr'] == 0) | (o['fr'] > fi + 240))).sum() < 3: continue  # 서리에 들고 4초 이상 살아 있음(붙잡힘)
        for _ in range(40):
            cp = int(rng.choice([0, 1, 2])); Rp = S.PLANET[cp][1]
            P = (round(rng.uniform(900, 1600)), round(rng.uniform(120, 636)))
            B = (round(rng.uniform(700, 1600)), round(rng.uniform(100, 656)))
            if far(P, (ix, iy), Ri+Rp+20) and far(B, (ix, iy), Ri+BH[1]+20) and far(B, P, Rp+BH[1]+20) and not hidden(*B) and not hidden(*P):
                lay['planets'].append(dict(p=P, cls=cp)); lay['bh'] = [B]; return lay


def plans(lay):
    F = int(round(lay['fuel']*60)); A1 = np.arange(0, 180, 12); N1s = np.unique(np.round(F*np.array([0.2, 0.35, 0.5])).astype(int))
    AA, NN = np.meshgrid(A1, N1s, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    fi, _ = frost_in(lay, A, N); ok = fi >= 0
    return np.array([(a, a+n, b+d, b+d+(F-n), d) for a, n, b in zip(A[ok], N[ok], fi[ok]) for d in range(0, 300, 6)]).reshape(-1, 5)


def hmap(lay, R, chunk=4000, **kw):
    H = None
    for s in range(0, len(R), chunk):
        r = R[s:s+chunk]
        _, h, _, _, _ = run_r(lay, r[:, 0], r[:, 1], A2=r[:, 2], B2=r[:, 3], maxf=MAXF, dil=2, **kw)
        H = h if H is None else np.concatenate([H, h], 2)
    return H


def score(lay, single, top=3):
    R = plans(lay)
    if len(R) < 300: return []
    Hn = hmap(lay, R)
    ys, xs = np.mgrid[0:Hn.shape[0], 0:Hn.shape[1]] * CELL
    I, P = lay['planets']; B = lay['bh'][0]
    nA = np.zeros(Hn.shape[:2], int)
    for a in np.unique(R[:, 0]): nA += Hn[:, :, R[:, 0] == a].any(2)
    ok = (xs >= 60) & (xs <= WB[2]-60) & (ys >= 60) & (ys <= WB[3]-60) & ~np.vectorize(hidden)(xs, ys) & (nA >= 8)
    for q, r in ((I['p'], S.PLANET[I['cls']][0]+70), (P['p'], S.PLANET[P['cls']][0]+40), (B, 80)): ok &= np.hypot(xs-q[0], ys-q[1]) > r
    if not ok.any(): return []
    bad = hmap(lay, single).any(2)
    for l, kw in ((lay, dict(ability_on=False)), (dict(lay, planets=[P]), {}), (dict(lay, planets=[I]), {})):
        if not (ok & ~bad).any(): return []
        bad |= hmap(l, R, **kw).any(2)
    out = []
    for gy, gx in zip(*np.nonzero(ok & ~bad)):
        h = Hn[gy, gx]
        out.append((int(nA[gy, gx]), len(set(R[h, 4].tolist())), int(h.sum()), int(gx*CELL), int(gy*CELL)))
    out.sort(reverse=True); return out[:top]


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay, singles(int(round(lay['fuel']*60)))); k += 1
        if s: res.append((s[0], s, lay)); print('HIT', s[0], lay, flush=True)
    res.sort(key=lambda r: r[0], reverse=True)
    for r in res[:4]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
