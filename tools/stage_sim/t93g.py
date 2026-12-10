# T93 Stage 52 배치 생성(sim20): 바람 띠가 마그네타 쪽으로 실어 감 + SGR 링 노출. 링 끔(SGR_STEP→0)으로 L=0 경로만 보고
#  Goal 칸 후보를 센다. 후보 칸 = 기본 (A,N) 중 같은 A에서 N 연속 ≥ NRUN(프레임)이 닿고, 방치·톡(N ≤ 3)·바람 끔·마그네타 능력 무효·
#  중력 끔은 안 닿고, 그 길의 링 반경 안 프레임(노출) 중앙값이 EXP0~EXP1. 점수 = 후보 칸 수.
#  (2차) 좋은 A가 모두 띠 안(방치 길 띠 나오는 프레임 이하) = 판단 ② "띠 안에서 밀기"(꺾이기 전 속도, T92 교훈).
#  사용: python t93g.py <seed> <수>  → 줄마다 점수 + 배치 json. 확정은 t93cov/t93x(링 켬)로.
import os, sys, json, numpy as np
import sim20
from sim20 import run
from sim9 import PLANET
sim20.SGR_STEP = 1e-6
C = 24; NX, NY = 48, 27; R = 44.0; k = int(np.ceil(R/C))
DISK = [(dy, dx) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if np.hypot(dx, dy)*C <= R]
As = np.arange(0, 121, 10); NST = 4; Ns = np.arange(0, 61, NST)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
NRUN = int(os.environ.get('NRUN', 12)); EXP0 = int(os.environ.get('EXP0', 90)); EXP1 = int(os.environ.get('EXP1', 180))


def cover(lay, **kw):
    o = run(lay, AA, AA + NN, L=0, maxf=900, trace=True, **kw)
    V = np.zeros((len(AA), NY, NX), bool); dead = o['fr']; p = lay['planets'][0]; gr = PLANET[p['cls']][1]
    expo = np.zeros(len(AA), int)
    for f, (x, y, *_) in enumerate(o['tr']):
        alive = (dead == 0) | (f < dead - 1)
        expo += alive & (np.hypot(x - p['p'][0], y - p['p'][1]) < gr)
        ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C); idx = np.where(ins)[0]
        V[idx, (y[idx]//C).astype(int), (x[idx]//C).astype(int)] = True
    D = np.zeros_like(V)
    for dy, dx in DISK: D |= np.roll(np.roll(V, dy, 1), dx, 2)
    return D.reshape(len(AA), -1), expo


def band_exit(lay):
    w = lay['wind'][0]; a_ = np.radians(w['ang']); ca, sa = np.cos(a_), np.sin(a_)
    o = run(lay, [0], [0], L=0, maxf=400, trace=True); last = 0
    for f, (x, y, *_) in enumerate(o['tr']):
        rx = x[0] - w['p'][0]; ry = y[0] - w['p'][1]
        if abs(rx*ca + ry*sa) < w['size'][0]/2 and abs(-rx*sa + ry*ca) < w['size'][1]/2: last = f
    return last


def score(lay):
    M, ex = cover(lay)
    off = cover(dict(lay, planets=[dict(lay['planets'][0], item='ability_off')]))[0].any(0) | cover(lay, wind_on=False)[0].any(0) | cover(lay, grav=False)[0].any(0)
    M3 = M.reshape(len(As), len(Ns), -1)
    bad = off | M3[:, 0].any(0) | M3[:, 1].any(0)
    cur = np.zeros((len(As), M.shape[1]), int); mx = cur.copy()
    for j in range(len(Ns)): cur = np.where(M3[:, j], cur + 1, 0); mx = np.maximum(mx, cur)
    goodA = (mx*NST >= NRUN) & ~bad[None, :]
    E = band_exit(lay)
    good = goodA.any(0) & ~goodA[As > E].any(0)  # 좋은 A가 모두 띠 안(방치 길이 띠를 나오기 전)
    cells = []
    for c in np.where(good)[0]:
        x, y = (c % NX)*C + 12, (c//NX)*C + 12
        if not (70 < x < 1080 and 70 < y < 580): continue
        if np.hypot(x - lay['planets'][0]['p'][0], y - lay['planets'][0]['p'][1]) < 120: continue
        e = np.median(ex[M[:, c]])
        if EXP0 <= e <= EXP1: cells.append((x, y, int(e)))
    return cells


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2])
    for _ in range(n):
        y0 = float(rng.uniform(150, 520)); v0 = float(rng.uniform(90, 180))
        ang = float(rng.choice([-1, 1])*rng.uniform(20, 60))
        wind = dict(p=[round(90 + rng.uniform(190, 300)), round(y0 + rng.uniform(-30, 30))], size=[round(rng.uniform(220, 320)), round(rng.uniform(100, 140))], ang=round(ang))
        cls = int(rng.integers(0, 2))
        mp = [round(rng.uniform(450, 800)), round(rng.uniform(130, 520))]
        lay = dict(fuel=1.0, ship=[90, round(y0)], v0=[round(v0), 0], planets=[dict(cls=cls, p=mp, ab='magnetar', spin=int(rng.choice([-1, 1])), phase=0.0)], wind=[wind], G=None, star=None)
        # 바람 띠와 마그네타 몸체가 겹치면 버림
        if np.hypot(mp[0] - wind['p'][0], mp[1] - wind['p'][1]) < PLANET[cls][0] + 120: continue
        cs = score(lay)
        if cs: print(len(cs), int(np.median([c[2] for c in cs])), json.dumps(lay), flush=True)
