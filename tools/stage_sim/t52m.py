# T52 3판(t52r 복사): 블랙홀 대신 자기장 행성 M이 마지막 휨, 블랙홀 B는 근처 위험(영향권 안 겹침). 서리로 느려지면 자기장이 작게 감는다.
# 원본 설명: T52 Stage 29 배치 탐색(큰 맵 1728x756): 출발 → 얼음 행성 P(서리 제동 + 중력으로 휨) → 블랙홀 B 가장자리(휨) → Goal.
#  계획 = 첫 추진 (A1, N1) → 서리 영역(몸체+60)을 나온 프레임 + d 뒤 남은 연료 끝까지 꾹.
#  좋은 Goal 칸 = 여러 A1·d로 지나고, 한 번 밀기·서리 끔·B 제거·P 제거로는 못 지남(t50r 방식, 24px 칸).
#  사용: python t52r.py <seed> <seconds>
import sys, time, numpy as np, sim12 as S
from sim9 import BH
from t49lib import run_r, CELL
from t50r import hidden, singles, WB
MAXF = 1800


def tr1(lay, A, N, **kw):
    o = S.run(lay, [A], [A+N], maxf=MAXF, trace=True, **kw)
    X = np.array([t[0][0] for t in o['tr']]); Y = np.array([t[1][0] for t in o['tr']])
    VX = np.array([t[2][0] for t in o['tr']]); VY = np.array([t[3][0] for t in o['tr']])
    e = o['fr'][0]-1 if o['fr'][0] > 0 else len(X)
    return o, X[:e], Y[:e], VX[:e], VY[:e]


def frost_exit(lay, A, N):  # 서리 영역을 처음 나온 프레임(-1 = 안 들어감/안 나옴)
    P = lay['planets'][0]; z = S.PLANET[P['cls']][0] + S.FROST_MARGIN
    o = S.run(lay, A, A+N, maxf=MAXF, trace=True)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); T = len(X)
    alive = np.arange(T)[:, None] < np.where(o['fr'] > 0, o['fr']-1, T)[None, :]
    ins = (np.hypot(X-P['p'][0], Y-P['p'][1]) < z) & alive; ent = np.maximum.accumulate(ins, 0)
    out = ent & ~ins & alive
    return np.where(out.any(0), np.argmax(out, 0), -1)


def gen(rng):
    while True:
        sx = rng.uniform(100, 380); sy = rng.uniform(200, 640)
        if hidden(sx, sy): continue
        c1 = int(rng.choice([0, 1])); b1, R1 = S.PLANET[c1][:2]
        px = rng.uniform(480, 820); py = rng.uniform(150, 600)
        d0 = np.hypot(px-sx, py-sy)
        if d0 < R1 + 40: continue
        u = np.array([px-sx, py-sy])/d0; perp = np.array([-u[1], u[0]])*rng.choice([-1, 1])
        tgt = np.array([px, py]) + perp*rng.uniform(b1+70, R1+40)
        vmax = float(rng.choice([250, 300, 350, 410])); sp = vmax*rng.uniform(0.4, 0.65)
        v = tgt - (sx, sy); v = v/np.hypot(*v)*sp
        fuel = round(float((vmax-sp)/S.TH*rng.uniform(2.0, 2.6)), 2); F = int(round(fuel*60))
        lay = dict(ship=(round(sx), round(sy)), v0=(round(v[0]), round(v[1])), fuel=fuel, wb=WB, vmax=vmax,
                   planets=[dict(p=(round(px), round(py)), cls=c1, ab='ice')], bh=[], margin=160)
        A6 = np.array([0, 0, 40, 40, 80, 80]); N6 = np.array([F//3, 2*F//3]*3)
        o6 = S.run(lay, A6, A6+N6, maxf=700)
        good = (o6['frost_f'] > 0) & (o6['res'] != 2)
        if good.sum() < 3: continue
        i = int(np.nonzero(good)[0][len(np.nonzero(good)[0])//2])
        fe = frost_exit(lay, A6[i:i+1], N6[i:i+1])[0]
        if fe < 0: continue
        o, X, Y, VX, VY = tr1(lay, int(A6[i]), int(N6[i]))
        if len(X) < fe+60: continue
        j = int(rng.integers(fe+30, min(len(X), fe+260)))
        vv = np.array([VX[j], VY[j]]); vv /= np.hypot(*vv) + 1e-9; sg = rng.choice([-1, 1])
        cm = int(rng.choice([0, 1])); bm, Rm = S.PLANET[cm][:2]; off = rng.uniform(bm+20, bm+S.MAG_MARGIN+40)
        mx = X[j] - vv[1]*sg*off; my = Y[j] + vv[0]*sg*off
        if not (100 < mx < WB[2]-100 and 90 < my < WB[3]-90) or hidden(mx, my): continue
        if np.hypot(mx-px, my-py) < R1 + Rm + 20: continue
        lay['planets'].append(dict(p=(round(mx), round(my)), cls=cm, ab='mag', spin=int(rng.choice([-1, 1]))))
        for _ in range(40):
            B = (round(rng.uniform(300, 1650)), round(rng.uniform(80, 676)))
            if all(np.hypot(B[0]-q[0], B[1]-q[1]) > S.PLANET[c][1] + BH[1] + 20 for q, c in ((( px, py), c1), ((mx, my), cm)))                and np.hypot(B[0]-sx, B[1]-sy) > BH[1] + 40 and not hidden(*B): break
        else: continue
        lay['bh'] = [B]
        return lay


def plans(lay):
    F = int(round(lay['fuel']*60)); A1 = np.arange(0, 180, 6); N1s = np.unique(np.round(F*np.array([0.3, 0.45, 0.6])).astype(int))
    AA, NN = np.meshgrid(A1, N1s, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    fe = frost_exit(lay, A, N); ok = fe >= 0
    ds = np.arange(0, 150, 6)
    return np.array([(a, a+n, b+d, b+d+(F-n), d) for a, n, b in zip(A[ok], N[ok], fe[ok]) for d in ds]).reshape(-1, 5)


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
    P, M = lay['planets']; bP, RP = S.PLANET[P['cls']][:2]; B = lay['bh'][0]; bM = S.PLANET[M['cls']][0]
    nA = np.zeros(Hn.shape[:2], int)
    for a in np.unique(R[:, 0]): nA += Hn[:, :, R[:, 0] == a].any(2)
    ok = (xs >= 60) & (xs <= WB[2]-60) & (ys >= 60) & (ys <= WB[3]-60) & (np.hypot(xs-P['p'][0], ys-P['p'][1]) > bP+60)
    ok &= (np.hypot(xs-B[0], ys-B[1]) > 90) & (np.hypot(xs-M['p'][0], ys-M['p'][1]) > bM+40)
    ok &= ~np.vectorize(hidden)(xs, ys) & (nA >= 6) & (xs > max(P['p'][0], 700))
    if not ok.any(): return []
    bad = hmap(lay, single).mean(2) > 0.003
    Pn = {k: v for k, v in P.items() if k != 'ab'}; Mn = {k: v for k, v in M.items() if k not in ('ab', 'spin')}
    for l, kw in ((dict(lay, planets=[Pn, M]), {}), (dict(lay, planets=[P, Mn]), {}), (dict(lay, planets=[M]), {}), (dict(lay, planets=[P]), {})):
        if not (ok & ~bad).any(): return []
        bad |= hmap(l, R, **kw).mean(2) > 0.003
    out = []
    for gy, gx in zip(*np.nonzero(ok & ~bad)):
        h = Hn[gy, gx]; nN = len(set((R[h, 1]-R[h, 0]).tolist())); nd = len(set(R[h, 4].tolist()))
        if nN >= 2 and nd >= 5: out.append((int(nA[gy, gx]), nN, nd, int(h.sum()), int(gx*CELL), int(gy*CELL)))
    out.sort(reverse=True); return out[:top]


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay, singles(int(round(lay['fuel']*60)))); k += 1
        if s: res.append((s[0], s, lay)); print('HIT', s[0], lay, flush=True)
    res.sort(key=lambda r: r[0], reverse=True)
    for r in res[:4]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
