# T40 배치 탐색: 펄서 하나, 켜짐/꺼짐 약 2초. Goal 칸 지도(24px)로 4차 타이밍 기준을 대강 거른다.
# 칸마다: good L(길이 연속 30프레임 또는 꾹) & 펄서 끔 궤적이 안 닿음 → 주기 안 최장 연속(순환) ≥ 96, anyWIN 없는 틈 ≥ 40.
# 3판: 방치 WIN 칸 제외, anyWIN 없는 틈 ≥ 36(시작 0.5초 실패 자리). 정확한 값은 t40.py로 다시 잰다.
# python t40s.py <seed> <count> [out.jsonl]
import sys, json, time, numpy as np, sim11 as S
CELL = 24; LS = 4; NS = 3
def raster(lay, Ls, lens, fly=700, **kw):
    H = np.zeros((648//CELL+1, 1152//CELL+1, len(Ls), len(lens)), bool)
    for i, L in enumerate(Ls):
        o = S.run(lay, np.full(len(lens), L), L+lens, L=int(L), maxf=int(L)+fly, trace=True, **kw)
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
        alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1-L, len(X))[None, :]
        gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
        m = alive & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
        fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], i, si] = True
    return H
def cyc_runs(v):
    n = len(v)
    if v.all(): return n, 0
    k = int(np.argmin(v)); vv = np.roll(v, -k); best = cur = 0; bs = 0
    for i, x in enumerate(vv):
        cur = cur+1 if x else 0
        if cur > best: best = cur; bs = (i-cur+1+k) % n
    return best, bs
def score(lay):
    F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]; per = int(round((pu['on']+pu['off'])*60))
    Ls = np.arange(0, per, LS); lens = np.array(sorted(set(list(range(0, F+1, NS)) + [F])))
    H = raster(lay, Ls, lens)
    Hoff = raster(lay, Ls[:1], lens, pulsar_on_flag=False).any((2, 3))
    from scipy.ndimage import binary_dilation
    Hoff = binary_dilation(Hoff, iterations=2)
    c = np.zeros(H.shape[:3], int); run = np.zeros(H.shape[:3], bool)
    for j in range(len(lens)-1):
        c = np.where(H[:, :, :, j], c+1, 0); run |= c >= 10
    good = run | H[:, :, :, -1]
    sd = lambda A: binary_dilation(A, structure=np.ones((3, 3, 1), bool))
    anyW = H.any(3); idle = H[:, :, :, 0].any(2)
    ys, xs = np.mgrid[0:H.shape[0], 0:H.shape[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 560) & ~((xs < 400) & (ys < 120)) & ~((xs > 640) & (ys > 430)) & ~Hoff & ~idle
    ok &= np.hypot(xs-pu['p'][0], ys-pu['p'][1]) > 110
    ok &= np.hypot(xs-lay['ship'][0], ys-lay['ship'][1]) > 250
    best = None
    for gy, gx in zip(*np.nonzero(ok)):
        w, s = cyc_runs(good[gy, gx])
        if w*LS < 100: continue
        gap, _ = cyc_runs(~anyW[gy, gx])
        if gap*LS < 36: continue
        rec = (w*LS, gap*LS, int(Ls[s]), [int(gx*CELL), int(gy*CELL)])
        if best is None or rec[0] > best[0]: best = rec
    return best
def rect_dist(px, py, x0, y0, x1, y1):
    return np.hypot(max(x0-px, 0, px-x1), max(y0-py, 0, py-y1))
def gen(rng):
    while True:
        sx = rng.uniform(80, 320); sy = rng.uniform(130, 500)
        px = rng.uniform(380, 800); py = rng.uniform(150, 400)
        if rect_dist(px, py, 690, 570, 1128, 632) < 262: continue
        if 688 < px < 1128 and py > 450: continue
        if sx < 380 and sy < 110: continue
        if np.hypot(px-sx, py-sy) < 300: continue
        ang = rng.uniform(-0.6, 0.6); sp = rng.uniform(40, 110)
        on = float(rng.choice([1.5, 2.0, 2.5])); off = float(rng.choice([1.5, 2.0, 2.5]))
        return dict(ship=(round(sx), round(sy)), v0=(round(sp*np.cos(ang)), round(sp*np.sin(ang))),
                    fuel=float(rng.choice([1.0, 1.25, 1.5, 2.0])), pulsar=[dict(p=(round(px), round(py)), on=on, off=off, phase=0.0)])
if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); fn = sys.argv[3] if len(sys.argv) > 3 else None
    rng = np.random.default_rng(seed); t0 = time.time()
    for k in range(cnt):
        lay = gen(rng); s = score(lay)
        if s:
            print(seed, k, s, json.dumps(lay), flush=True)
            if fn:
                with open(fn, 'a') as fh: fh.write(json.dumps(dict(lay=lay, top=s)) + '\n')
    print('done', seed, cnt, round(time.time()-t0, 1), flush=True)
