# T45 Stage 23(가스 구름 입문) 배치 탐색. 정지 배치: 출발 + 보통 행성 하나 + 구름 하나, 출발 L=0, 추진 한 구간 [A, A+N).
# 구름은 물리가 없다 → 필수성 = "결정(추진 시작·끝)이 구름 안"(PLAN 4차 공통 기준). 추진은 진행 방향뿐이라
#  행성 중력으로 휘는 길 위에서는 "언제 누르나"가 곧 "어느 방향으로 미나"다 → 구름을 휘는 구간 위에 둔다.
# 구름 자리 = 방치 궤적 위 한 점(프레임 k), 구름 원이 행성 몸체 + 30과 겹치지 않음(구름 안·아래 충돌 대상 금지).
# 계획마다 D = 시작 프레임에 구름 안 | (끝까지 꾹이 아니고) 끝 프레임에 구름 안.
# 칸 지나감 = 궤적이 칸에서 2칸(48px) 안(Goal 닿음 44 근사). 좋은 칸 = 칸을 지나는 계획 중 D 아닌 것 0, D이고 연료 70% 이상인 것 8개 이상, 중력 끔(= 행성 제거)으로 못 닿음.
# 점수 = 시작이 구름 안인 WIN 수. 사용: python t45r.py <seed> <seconds>
import sys, time, numpy as np, sim12 as S
from scipy.ndimage import binary_dilation
CELL = 24


def clouded(lay, X, Y):
    c = lay['clouds'][0]; return np.hypot(X-c['p'][0], Y-c['p'][1]) < c['r']


def cells(lay, As, lens, maxf=900, **kw):
    AA, NN = np.meshgrid(As, lens); A = AA.ravel(); N = NN.ravel()
    o = S.run(lay, A, A+N, L=0, maxf=maxf, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    nf = len(X); end = np.where(o['fr'] > 0, o['fr']-1, nf)
    alive = np.arange(nf)[:, None] < end[None, :]
    H = np.zeros((648//CELL+1, 1152//CELL+1, len(A)), bool)
    gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
    m = alive & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
    fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], si] = True
    H = binary_dilation(H, structure=np.ones((3, 3, 1), bool), iterations=2)  # Goal 닿음 반경 44 ≈ 2칸
    if 'clouds' in lay:
        C = clouded(lay, X, Y); F = int(round(lay['fuel']*60))
        ia = np.clip(A-1, 0, nf-1); ib = np.clip(A+N-1, 0, nf-1)
        s_in = C[ia, np.arange(len(A))] & (N > 0)
        e_in = C[ib, np.arange(len(A))] & (N > 0) & (N < F)
        o['s_in'] = s_in; o['D'] = s_in | e_in
    p = lay['planets'][0]['p']; o['dmin'] = np.where(alive, np.hypot(X-p[0], Y-p[1]), 1e9).min(0)
    return H, A, N, o


def score(lay, top=3):
    F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1, 3); As = np.arange(0, lay['amax'], 4)
    Hn, A, N, o = cells(lay, As, lens)
    Hg, _, _, _ = cells(lay, As, lens, grav=False)
    body = S.PLANET[lay['planets'][0]['cls']][0]
    okf = (o['used'] >= 0.7) & (o['dmin'] >= body + 30)
    bad = Hg.any(2)
    ys, xs = np.mgrid[0:bad.shape[0], 0:bad.shape[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 140)) & ~((xs > 660) & (ys > 440))
    p = lay['planets'][0]['p']; c = lay['clouds'][0]
    ok &= np.hypot(xs-p[0], ys-p[1]) > body + 60
    ok &= np.hypot(xs-c['p'][0], ys-c['p'][1]) > c['r'] + 50
    ok &= np.hypot(xs-lay['ship'][0], ys-lay['ship'][1]) > 250
    out = []
    for gy, gx in zip(*np.nonzero(~bad & ok)):
        h = Hn[gy, gx]
        if (h & ~o['D']).any(): continue
        W = h & okf & o['D']
        if W.sum() < 8: continue
        out.append((int((W & o['s_in']).sum()), int(W.sum()), gx*CELL, gy*CELL))
    out.sort(reverse=True)
    return out[:top]


def gen(rng):
    while True:
        sx = rng.uniform(80, 340); sy = rng.uniform(150, 540)
        if sx < 370 and sy < 140: continue
        cls = int(rng.choice([1, 2])); body = S.PLANET[cls][0]
        px = rng.uniform(450, 820); py = rng.uniform(170, 450)
        if np.hypot(px-sx, py-sy) < 300: continue
        ang = np.arctan2(py-sy, px-sx) + rng.uniform(-0.6, 0.6); sp = rng.uniform(60, 140)
        lay = dict(ship=(round(sx), round(sy)), v0=(round(sp*np.cos(ang)), round(sp*np.sin(ang))),
                   fuel=float(rng.choice([0.8, 1.0, 1.2, 1.5])),
                   planets=[dict(p=(round(px), round(py)), cls=cls)])
        o = S.run(lay, [0], [0], maxf=900, trace=True)
        X = np.array([t[0][0] for t in o['tr']]); Y = np.array([t[1][0] for t in o['tr']])
        end = len(X) if o['fr'][0] == 0 else o['fr'][0]-1
        d = np.hypot(X-px, Y-py); infl = np.nonzero((d < S.PLANET[cls][1]) & (np.arange(len(X)) < end))[0]
        if len(infl) < 40: continue
        k = int(rng.choice(infl))
        r = float(rng.choice([80, 95, 110]))
        cx, cy = X[k], Y[k]
        if np.hypot(cx-px, cy-py) < r + body + 30 or np.hypot(cx-sx, cy-sy) < r + 60: continue
        lay['clouds'] = [dict(p=(round(cx), round(cy)), r=r)]
        lay['amax'] = int(min(k + 120, 400))
        return lay


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay); k += 1
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:5]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
