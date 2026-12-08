# T49 Stage 26(큰 맵, 2016x756) 구간 1 탐색: 출발 + 보통 행성 P1 + 충전 정거장 자리.
#  한 구간 추진 (A, N) 격자. 정거장 자리 = 구간 1 뒤(x 900~1250) 격자점 중 P1 영향권 밖, 방치·P1 제거(중력 끔)로는 못 지나고
#  여러 A의 계획이 지나는 곳. 계획은 끝까지 꾹에 가까운 것(N >= F-6)만 = 정거장 없이는 둘째 추진 연료가 없다. 점수 = 지나는 계획의 A 칸 수. 사용: python t49a.py <seed> <seconds>
import sys, time, numpy as np, sim12 as S
from t49lib import run_r, CELL
WB = (0, 0, 2016, 756)


def gen(rng):
    while True:
        sx = rng.uniform(120, 320); sy = rng.uniform(160, 600)
        cls = int(rng.choice([1, 2])); body, Rp = S.PLANET[cls][:2]
        px = rng.uniform(520, 760); py = rng.uniform(200, 560)
        d0 = np.hypot(px-sx, py-sy)
        if d0 < Rp + 30: continue
        u = np.array([px-sx, py-sy])/d0; perp = np.array([-u[1], u[0]])*rng.choice([-1, 1])
        tgt = np.array([px, py]) + perp*body*rng.uniform(0.8, 3.0)
        v = tgt - (sx, sy); sp = rng.uniform(70, 180); v = v/np.hypot(*v)*sp
        return dict(ship=(round(sx), round(sy)), v0=(round(v[0]), round(v[1])), fuel=float(rng.choice([1.0, 1.2, 1.5])),
                    wb=WB, planets=[dict(p=(round(px), round(py)), cls=cls)])


def traj(lay, A, N, maxf=900, **kw):
    o = S.run(lay, A, A+N, maxf=maxf, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    end = np.where(o['fr'] > 0, o['fr']-1, len(X))
    alive = np.arange(len(X))[:, None] < end[None, :]
    return o, X, Y, alive


def score(lay, top=3):
    F = int(round(lay['fuel']*60)); As = np.arange(0, 240, 2); lens = np.array([F])
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    o, H, X, Y, al = run_r(lay, A, A+N)
    _, Hg, _, _, _ = run_r(lay, np.array([0, 0]), np.array([0, F]), grav=False, dil=2)
    _, Hi, _, _, _ = run_r(lay, np.array([0]), np.array([0]), dil=2)
    bad = Hg.any(2) | Hi.any(2)
    p = lay['planets'][0]; Rp = S.PLANET[p['cls']][1]
    ys, xs = np.mgrid[0:bad.shape[0], 0:bad.shape[1]] * CELL
    ok = ~bad & (xs >= 900) & (xs <= 1250) & (ys >= 100) & (ys <= 660) & (np.hypot(xs-p['p'][0], ys-p['p'][1]) > Rp + 60)
    out = []
    for gy, gx in zip(*np.nonzero(ok)):
        hit = H[gy, gx]
        if hit.sum() < 4: continue
        out.append((len(set(A[hit].tolist())), int(hit.sum()), int(gx*CELL), int(gy*CELL)))
    out.sort(reverse=True)
    return out[:top]


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay); k += 1
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:4]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
