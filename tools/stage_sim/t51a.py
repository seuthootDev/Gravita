# T51 구간 1 탐색(행성 → 웜홀 입구): 출발 + 행성 P1(등급 무작위) + 웜홀 입구 E(기준 궤적 위)(출구 X는 오른쪽 빈 곳 고정).
#  계획 = (A 0..120 step 10) × (N 1..F step 3). 좋은 배치 = 방치 실패(블랙홀/맵 밖, 웜홀 안 탐) · 웜홀 타는 계획이 많고
#  (A마다 N 연속 창) · 웜홀 들어갈 때 속도 방향 퍼짐이 작음. 사용: python t51a.py <seed> <초>
import sys, time, numpy as np, sim12 as S
WB = (0, 0, 1728, 756); XP = (1300, 380)


def gen(rng):
    sx = rng.uniform(120, 300); sy = rng.uniform(150, 610)
    bx = rng.uniform(sx+250, sx+550); c = int(rng.choice([0, 1, 2])); b, R = S.PLANET[c][:2]; by = sy + rng.choice([-1, 1])*rng.uniform(40, R+40)
    if not (60 < by < 700) or bx > 760: return None
    sp = rng.uniform(70, 130); ang = rng.uniform(-0.6, 0.6)
    vmax = float(rng.choice([250, 300, 350])); fuel = float(rng.choice([1.2, 1.5, 1.8]))
    lay = dict(ship=(round(sx), round(sy)), v0=(round(sp*np.cos(ang)), round(sp*np.sin(ang))), vmax=vmax, wb=WB, margin=160,
               planets=[dict(p=(round(bx), round(by)), cls=c)], fuel=fuel)
    F = int(round(fuel*60)); A = int(rng.integers(0, 121)); N = int(rng.integers(F//4, F+1))
    o = S.run(lay, [A], [A+N], maxf=900, trace=True)
    X = np.array([t[0][0] for t in o['tr']]); Y = np.array([t[1][0] for t in o['tr']])
    e = o['fr'][0]-1 if o['fr'][0] > 0 else len(X)
    d = np.hypot(X[:e]-bx, Y[:e]-by); ins = np.nonzero(d < R)[0]
    if len(ins) == 0: return None
    k0 = np.nonzero((np.arange(e) > ins[-1]) & (d > R+40) & (X[:e] > 60) & (X[:e] < 860) & (Y[:e] > 60) & (Y[:e] < 700))[0]
    if len(k0) < 3: return None
    k = int(rng.choice(k0[:120])); ex, ey = X[k], Y[k]
    return dict(lay, worm=[dict(p=(round(ex), round(ey)), partner=1, off=(0, 0)), dict(p=XP, partner=0, off=(0, 0))])


def entry(lay, A, N, lag=0):
    o = S.run(lay, A, A+N, maxf=900, trace=True, lag=lag)
    X = np.array([t[0] for t in o['tr']]); VX = np.array([t[2] for t in o['tr']]); VY = np.array([t[3] for t in o['tr']])
    w = np.abs(X - XP[0]) < 1e-6  # 출구에 놓인 첫 프레임
    hit = w.any(0); k = np.argmax(w, 0); idx = np.arange(len(A))
    return hit, np.arctan2(VY[k, idx], VX[k, idx]), np.hypot(VX[k, idx], VY[k, idx]), k, o


def score(lay):
    F = int(round(lay['fuel']*60))
    h0, *_ = entry(lay, np.array([0]), np.array([0]))
    if h0[0]: return None
    AA, NN = np.meshgrid(np.arange(0, 121, 10), np.arange(1, F+1, 3), indexing='ij'); A = AA.ravel(); N = NN.ravel()
    hit, h, sp, k, o = entry(lay, A, N)
    if hit.mean() < 0.15: return None
    hl, *_ = entry(lay, A, N, lag=1); both = hit & hl
    H = both.reshape(AA.shape); runs = []
    for row in H:
        best = cur = 0
        for v in row: cur = cur+1 if v else 0; best = max(best, cur)
        runs.append(best)
    spread = float(np.degrees(np.ptp(np.unwrap(h[both])))) if both.sum() > 1 else 999
    return dict(frac=round(float(both.mean()), 2), rowsok=int(sum(r >= 4 for r in runs)), spread=round(spread, 1),
                sp=(int(sp[both].min()), int(sp[both].max())), kf=(int(k[both].min()), int(k[both].max())), h=round(float(np.median(h[both])), 2))


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; n = 0
    while time.time()-t0 < secs:
        lay = gen(rng)
        if lay is None: continue
        s = score(lay); n += 1
        if s and s['rowsok'] >= 9: res.append((s['rowsok'], -s['spread'], s, lay))
    res.sort(key=lambda r: (r[0], r[1]), reverse=True)
    for r in res[:8]: print(r[2], r[3])
    print('n', n, len(res), 'time', round(time.time()-t0, 1))
