# T44 Stage 22(자기장 방향 고르기) 배치 탐색. 정지 배치(출발 + 자기장 행성 둘, spin 반대), L=0, 추진 한 구간 [A, A+N).
# 칸 지도 5벌: 켬 / 행성0 자기장 끔 / 행성1 자기장 끔 / 전부 끔 / 제거(중력·자기장 끔).
# 좋은 칸(R = 맞는 행성, X = 틀린 행성) = 켬 WIN(연료 70% 이상, 두 몸체 + 30 이상) 8개 이상,
#  R 끔·전부 끔·제거로는 못 닿고(주변 2칸 포함), X 끔에서 켬에 없던 WIN 계획이 4개 이상(X 방향이 그 길을 막는다).
# 점수 = min(켬 WIN, X 끔 새 WIN × 3). 사용: python t44r.py <seed> <seconds>
import sys, time, copy, numpy as np, sim12 as S
from scipy.ndimage import binary_dilation
from t43r import CELL, AS, rect_dist

def strip(lay, i):
    l = copy.deepcopy(lay)
    if i == 'all':
        for p in l['planets']: p.pop('ab', None)
    else:
        l['planets'][i].pop('ab', None)
    return l

def cells(lay, lens, maxf=900, **kw):
    AA, NN = np.meshgrid(AS, lens); A = AA.ravel(); N = NN.ravel()
    o = S.run(lay, A, A+N, L=0, maxf=maxf, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
    H = np.zeros((648//CELL+1, 1152//CELL+1, len(A)), bool)
    gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
    m = alive & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
    fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], si] = True
    o['dmin'] = [np.where(alive, np.hypot(X-p['p'][0], Y-p['p'][1]), 1e9).min(0) for p in lay['planets']]
    return H, o

def score(lay, top=3):
    F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1, 3)
    Hn, o = cells(lay, lens)
    Ho = [cells(strip(lay, i), lens)[0] for i in (0, 1)]
    Ha, _ = cells(strip(lay, 'all'), lens)
    Hg, _ = cells(lay, lens, grav=False, ability_on=False)
    okf = o['used'] >= 0.7
    for i, p in enumerate(lay['planets']): okf &= o['dmin'][i] >= S.PLANET[p['cls']][0] + 30
    low = o['used'] < 0.7
    N0 = np.meshgrid(AS, lens)[1].ravel()
    ys, xs = np.mgrid[0:Hn.shape[0], 0:Hn.shape[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 140)) & ~((xs > 660) & (ys > 440))
    for p in lay['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > 150
    ok &= np.hypot(xs-lay['ship'][0], ys-lay['ship'][1]) > 250
    base_bad = Ha.any(2) | Hg.any(2)
    out = []
    for r in (0, 1):
        x = 1 - r
        bad = binary_dilation(base_bad | Ho[r].any(2), iterations=2)
        for gy, gx in zip(*np.nonzero(~bad & ok)):
            h = Hn[gy, gx]; W = h & okf
            if W.sum() < 8 or (h & low).sum() > W.sum() * 0.1 or (h & (N0 == 0)).any(): continue
            new = int((Ho[x][gy, gx] & ~h).sum())
            if new < 4: continue
            out.append((min(int(W.sum()), new*3), int(W.sum()), new, r, gx*CELL, gy*CELL))
    out.sort(reverse=True)
    good = []
    for c in out[:6]:
        e = exact(lay, (c[4], c[5]), c[3])
        if e: good.append((min(e['win'], e['new']*3),) + c[1:] + (e,))
        if len(good) >= top: break
    return good

def exact(lay, G, r):
    # Goal을 넣고 거친 격자(A 0..112 간격 16 × N 간격 2)로 정확 판정. 통과하면 지표 dict, 아니면 None.
    l = dict(lay, G=(int(G[0]), int(G[1]))); F = int(round(lay['fuel']*60))
    AA, NN = np.meshgrid(np.arange(0, 113, 16), np.arange(0, F+1, 2)); A = AA.ravel(); N = NN.ravel()
    run = lambda ly, **kw: S.run(ly, A, A+N, L=0, maxf=1300, **kw)
    o = run(l); W = o['res'] == 1
    if (W & (N == 0)).any() or W.sum() < 20: return None
    low = int((W & (o['used'] < 0.7)).sum())
    if low > W.sum() * 0.2: return None
    for ly, kw in ((strip(l, r), {}), (strip(l, 'all'), {}), (l, dict(grav=False, ability_on=False)), (l, dict(grav=False))):
        if (run(ly, **kw)['res'] == 1).any(): return None
    WX = run(strip(l, 1-r))['res'] == 1
    new = int((WX & ~W).sum())
    if new < 4: return None
    return dict(win=int(W.sum()), low=low, new=new, nA=int(len(set(A[W]))))

def gen(rng):
    while True:
        sx = rng.uniform(80, 300); sy = rng.uniform(150, 520)
        cls = [int(rng.choice([0, 1, 2])) for _ in range(2)]
        cx = rng.uniform(480, 800); cy = rng.uniform(200, 420); gap = rng.uniform(200, 380); tilt = rng.uniform(-0.6, 0.6)
        P = [(cx - np.sin(tilt)*gap/2*s, cy - np.cos(tilt)*gap/2*s) for s in (1, -1)]
        if any(rect_dist(px, py, 688, 480, 1128, 632) < 110 or py < 70 or py > 470 or px > 1000 for px, py in P): continue
        if min(np.hypot(px-sx, py-sy) for px, py in P) < 260: continue
        ang = np.arctan2(cy-sy, cx-sx) + rng.uniform(-0.35, 0.35); sp = rng.uniform(50, 140)
        sp0 = int(rng.choice([1, -1]))
        return dict(ship=(round(sx), round(sy)), v0=(round(sp*np.cos(ang)), round(sp*np.sin(ang))),
                    fuel=float(rng.choice([0.8, 1.0, 1.2, 1.5])), vmax=float(rng.choice([410, 320, 280])),
                    planets=[dict(p=(round(P[0][0]), round(P[0][1])), cls=cls[0], ab='mag', spin=sp0),
                             dict(p=(round(P[1][0]), round(P[1][1])), cls=cls[1], ab='mag', spin=-sp0)])

if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay); k += 1
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:5]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
