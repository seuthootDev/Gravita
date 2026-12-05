# T32 Stage 17(화염 입문) 배치 탐색 = t31r 복사, ab='fire'. 정지 배치(출발 + 화염 행성 하나), 출발 L=0, 추진 한 구간 [A, A+N).
# 좋은 칸 = 화염 켬에서 연료 70~95%로 닿고, 중력 끔으로는 못 닿고, 화염 끔에서만 닿는 계획(느리게 = 오래 돌아 과열)이 많은 칸.
# 점수 = min(Goal 칸 WIN 수, 과열(HEAT) 실패 계획 수). 화염 끔에서만 닿는 칸 조건은 뺐다(붙잡힌 궤도는 화염이 없어도 Goal에 못 감).
# 사용: python t32r.py <seed> <seconds>
import sys, time, numpy as np, sim12 as S
from scipy.ndimage import binary_erosion, binary_dilation
CELL = 24
AS = np.arange(0, 121, 8)
def cells(lay, lens, maxf=900, **kw):
    AA, NN = np.meshgrid(AS, lens); A = AA.ravel(); N = NN.ravel()
    o = S.run(lay, A, A+N, L=0, maxf=maxf, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
    H = np.zeros((648//CELL+1, 1152//CELL+1, len(A)), bool)
    gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
    m = alive & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
    fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], si] = True
    p = lay['planets'][0]['p']; D = np.where(alive, np.hypot(X-p[0], Y-p[1]), 1e9)
    o['dmin'] = D.min(0)
    return H, A, N, o
def rect_dist(px, py, x0, y0, x1, y1):
    return np.hypot(max(x0-px, 0, px-x1), max(y0-py, 0, py-y1))
def score(lay, top=3):
    F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1, 3)
    Hn, A, N, o = cells(lay, lens)
    Hi, _, _, oi = cells(lay, lens, ability_on=False)
    Hg, _, _, _ = cells(lay, lens, grav=False)
    body = S.PLANET[lay['planets'][0]['cls']][0]
    used = o['used']; okf = (used >= 0.7) & (o['dmin'] >= body + 40)
    low = used < 0.7
    oo = binary_dilation(Hg.any(2), iterations=2)
    ys, xs = np.mgrid[0:oo.shape[0], 0:oo.shape[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 140)) & ~((xs > 660) & (ys > 440))
    for p in lay['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > 180
    ok &= np.hypot(xs-lay['ship'][0], ys-lay['ship'][1]) > 250
    nheat = int((o['res'] == 8).sum())  # 과열 실패 계획 수(칸 무관). 느린 길이 붙잡혀 돌다 터지는 모양
    if nheat < 12: return []
    out = []
    for gy, gx in zip(*np.nonzero(~oo & ok)):
        h = Hn[gy, gx]; W = (h & okf).reshape(len(lens), len(AS))
        if W.sum() < 6: continue
        iceonly = nheat; nlow = int((h & low).sum())
        idle_off = bool(Hi[gy, gx][(A == 0) & (N == 0)].any())
        if nlow > W.sum() * 0.15: continue
        e = binary_erosion(W, np.ones((3, 3), bool), border_value=0)
        ph = float(np.median(o['peak_heat'][h & okf]))  # 칸 WIN의 최고 열(중앙값): 0.2 이상이면 게이지가 보인다
        out.append((min(int(W.sum()), iceonly), int(W.sum()), iceonly, nlow, idle_off, round(ph, 2), gx*CELL, gy*CELL))
    out.sort(reverse=True)
    return out[:top]
def gen(rng):
    while True:
        sx = rng.uniform(80, 340); sy = rng.uniform(130, 540)
        if sx < 370 and sy < 140: continue
        cls = int(rng.choice([1, 2])); R = (200, 240, 280)[cls]
        px = rng.uniform(350, 900); py = rng.uniform(140, 470)
        if rect_dist(px, py, 688, 480, 1128, 632) < R + 4: continue
        if np.hypot(px-sx, py-sy) < 260: continue
        d = np.hypot(px-sx, py-sy); b = rng.uniform(70, 230) * rng.choice([-1, 1])  # 충돌 겨냥이 대부분이라 조준 거리 b를 직접 뽑는다
        ang = np.arctan2(py-sy, px-sx) + np.arcsin(np.clip(b/d, -1, 1)); sp = rng.uniform(40, 130)
        return dict(ship=(round(sx), round(sy)), v0=(round(sp*np.cos(ang)), round(sp*np.sin(ang))),
                    fuel=float(rng.choice([0.8, 1.0, 1.2, 1.5])), vmax=float(rng.choice([410, 320, 280, 250, 220])), planets=[dict(p=(round(px), round(py)), cls=cls, ab='fire')])
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay); k += 1
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:5]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
