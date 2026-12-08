# T52 구간 1 탐색(블랙홀 새총): 출발 + 블랙홀 B 무작위, 속도 상한 vmax가 B 곁 속도를 깎아 나가는 상태를 모은다.
#  계획 = (A 0..120 step 10) × (N 1..F step 3). 좋은 배치 = B 영향권을 지나 나가는 계획이 많고(충돌·맵 밖 없이)
#  나갈 때 방향 퍼짐·위치 퍼짐이 작다. 출구 = 영향권(300) 안에 들어갔다가 처음 밖으로 나온 프레임. 사용: python t52a.py <seed> <초>
import sys, time, numpy as np, sim12 as S
from sim9 import BH
WB = (0, 0, 1728, 756); BR = BH[1]


def gen(rng):
    sx = rng.uniform(100, 280); sy = rng.uniform(120, 636)
    bx = rng.uniform(sx+330, sx+560); by = sy + rng.choice([-1, 1])*rng.uniform(150, 290)
    if not (90 < by < 666): return None
    sp = rng.uniform(60, 130); ang = rng.uniform(-0.5, 0.5)
    return dict(ship=(round(sx), round(sy)), v0=(round(sp*np.cos(ang)), round(sp*np.sin(ang))), vmax=float(rng.choice([300, 350, 410])),
                wb=WB, margin=160, bh=[(round(bx), round(by))], planets=[], fuel=float(rng.choice([1.2, 1.5, 1.8])))


def exits(lay, A, N, maxf=900):
    o = S.run(lay, A, A+N, maxf=maxf, trace=True)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    VX = np.array([t[2] for t in o['tr']]); VY = np.array([t[3] for t in o['tr']])
    bx, by = lay['bh'][0]; d = np.hypot(X-bx, Y-by); T = len(X); idx = np.arange(len(A))
    alive = np.arange(T)[:, None] < np.where(o['fr'] > 0, o['fr']-1, T)[None, :]
    ins = (d < BR) & alive; entered = np.maximum.accumulate(ins, 0)
    out = entered & ~ins & alive; ok = out.any(0); k = np.argmax(out, 0)
    return ok, k, X[k, idx], Y[k, idx], np.arctan2(VY[k, idx], VX[k, idx]), np.hypot(VX[k, idx], VY[k, idx]), o


def score(lay):
    F = int(round(lay['fuel']*60))
    AA, NN = np.meshgrid(np.arange(0, 121, 10), np.arange(1, F+1, 3), indexing='ij'); A = AA.ravel(); N = NN.ravel()
    ok, k, x, y, h, sp, o = exits(lay, A, N)
    ok &= (x > 300) & (x < 1300) & (y > 40) & (y < 716)
    if ok.mean() < 0.3: return None
    hh = np.unwrap(h[ok]); m = np.median(hh)
    tight = ok.copy(); tight[ok] = np.abs(hh-m) < np.radians(12)
    H = tight.reshape(AA.shape); rows = sum(r.sum() >= 4 for r in H)
    return dict(frac=round(float(tight.mean()), 2), rows=int(rows), h=round(float(np.degrees(m)), 1), sp=(int(sp[tight].min()), int(sp[tight].max())),
                x=(int(x[tight].min()), int(x[tight].max())), y=(int(y[tight].min()), int(y[tight].max())), k=(int(k[tight].min()), int(k[tight].max())))


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; n = 0
    while time.time()-t0 < secs:
        lay = gen(rng)
        if lay is None: continue
        s = score(lay); n += 1
        if s and s['rows'] >= 10: res.append((s['frac'], s, lay))
    res.sort(key=lambda r: r[0], reverse=True)
    for r in res[:8]: print(r[1], r[2])
    print('n', n, len(res), 'time', round(time.time()-t0, 1))
