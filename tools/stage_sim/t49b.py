# T49 구간 2 탐색: 구간 1(출발 + P1 + 정거장) 고정, 자기장 행성 M 무작위. 계획 = 구간 1 (A, N)으로 정거장을 먹은 것 중 표본 K개
#  × 둘째 추진 (cf + d, N2). 좋은 Goal 칸 = 조합이 8개 이상 지나고, 다음은 하나도 못 지남:
#  한 구간만(둘째 추진 없음) · 자기장 끔 · M 제거 · P1 제거 · 정거장 끔. 점수 = (구간1 계획 수, d 칸 수, 조합 수).
#  사용: python t49b.py "<lay1 with charger>" <seed> <seconds>
import sys, time, numpy as np, sim12 as S
from t49lib import run_r, CELL
MAXF = 1500


def plans1(lay, K=12):
    F = int(round(lay['fuel']*60)); As = np.arange(0, 240, 2); lens = np.arange(1, F+1)
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    o = S.run(lay, A, A+N, maxf=900); h = np.nonzero((o["charge_f"] >= 0) & (N == F))[0]
    k = h[np.linspace(0, len(h)-1, min(K, len(h))).astype(int)]
    avail = np.minimum(F, np.round(o['fuel'][k]*0 + 0).astype(int))  # 자리만
    return A[k], N[k], o['charge_f'][k], F


def combos(lay):
    A1, N1, cf, F = plans1(lay)
    ds = np.arange(0, 200, 8); n2s = np.arange(4, F+1, 4)
    rows = [(a, n, c+d, c+d+m, i) for i, (a, n, c) in enumerate(zip(A1, N1, cf)) for d in ds for m in n2s]
    R = np.array(rows); return R


def hmap(lay, R, chunk=4000, **kw):
    H = None
    for s in range(0, len(R), chunk):
        r = R[s:s+chunk]
        _, h, _, _, _ = run_r(lay, r[:, 0], r[:, 0]+r[:, 1], A2=r[:, 2], B2=r[:, 3], maxf=MAXF, dil=2, **kw)
        H = h if H is None else np.concatenate([H, h], 2)
    return H


def score(lay, R, single, top=3):
    p1, M = lay['planets']; Hn = hmap(lay, R)
    ys, xs = np.mgrid[0:Hn.shape[0], 0:Hn.shape[1]] * CELL
    body = S.PLANET[M['cls']][0]; K = R[:, 4].max()+1
    npl = np.zeros(Hn.shape[:2], int)
    for i in range(K): npl += Hn[:, :, R[:, 4] == i].any(2)
    ok = (xs >= 1450) & (xs <= 1980) & (ys >= 60) & (ys <= 690) & ~((xs > 1190) & (ys > 620)) & (np.hypot(xs-M['p'][0], ys-M['p'][1]) > body+70)
    ok &= npl >= max(3, K//3)
    if not ok.any(): return []
    noP1 = dict(lay, planets=[M]); noM = dict(lay, planets=[p1])
    bad = hmap(lay, single).any(2)
    for kw, l, RR in ((dict(charger_on=False), lay, R), ({}, noM, R), ({}, noP1, R), ({}, noP1, single)):
        if not (ok & ~bad).any(): return []
        bad |= hmap(l, RR, **kw).any(2)
    magb = hmap(lay, R, ability_on=False).any(2) | hmap(lay, single, ability_on=False).any(2)
    out = []
    for gy, gx in zip(*np.nonzero(ok & ~bad)):
        h = Hn[gy, gx]
        out.append((int(not magb[gy, gx]), int(npl[gy, gx]), len(set((R[h, 2]-R[h, 0]).tolist())), int(h.sum()), int(gx*CELL), int(gy*CELL)))
    out.sort(reverse=True); return out[:top]


def path(lay1):
    A1, N1, cf, F = plans1(lay1, K=3)
    o = S.run(lay1, A1[1:2], A1[1:2]+N1[1:2], maxf=MAXF, trace=True)
    X = np.array([t[0][0] for t in o['tr']]); Y = np.array([t[1][0] for t in o['tr']])
    VX = np.array([t[2][0] for t in o['tr']]); VY = np.array([t[3][0] for t in o['tr']])
    e = o['fr'][0]-1 if o['fr'][0] > 0 else len(X)
    return X[cf[1]:e], Y[cf[1]:e], VX[cf[1]:e], VY[cf[1]:e]


def gen(rng, lay1, P):
    p1 = lay1['planets'][0]; R1 = S.PLANET[p1['cls']][1]; ch = lay1['charger'][0]; X, Y, VX, VY = P
    while True:
        cls = int(rng.choice([1, 2])); body, Rm = S.PLANET[cls][:2]
        k = int(rng.integers(0, len(X))); v = np.array([VX[k], VY[k]]); v /= np.hypot(*v)
        sg = rng.choice([-1, 1]); off = (body + S.MAG_MARGIN)*rng.uniform(0.3, 1.8)
        mx = X[k] - v[1]*sg*off; my = Y[k] + v[0]*sg*off
        if not (150 < mx < 1866 and 60 < my < 700): continue
        if np.hypot(mx-p1['p'][0], my-p1['p'][1]) < R1 + Rm + 10 or np.hypot(mx-ch[0], my-ch[1]) < Rm + 20: continue
        return dict(lay1, planets=[p1, dict(p=(round(mx), round(my)), cls=cls, ab='mag', spin=int(rng.choice([1, -1])))])


if __name__ == '__main__':
    lay1 = eval(sys.argv[1]); rng = np.random.default_rng(int(sys.argv[2])); secs = float(sys.argv[3])
    R = combos(lay1); F = int(round(lay1['fuel']*60))
    AA, NN = np.meshgrid(np.arange(0, 240, 4), np.arange(0, F+1, 3), indexing='ij')
    single = np.stack([AA.ravel(), NN.ravel(), np.zeros(AA.size, int), np.zeros(AA.size, int), np.zeros(AA.size, int)], 1)
    P = path(lay1); print('combos', len(R), 'path', len(P[0])); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng, lay1, P); s = score(lay, R, single); k += 1
        if s: res.append((s[0], s, lay)); print('HIT', s[0], lay['planets'][1], flush=True)
    res.sort(key=lambda r: r[0], reverse=True)
    for r in res[:4]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
