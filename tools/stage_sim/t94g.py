# T94 Stage 53 배치 생성(sim20, t93g 틀): 출발 직선 옆 마그네타(바깥 꺾임) → 꺾인 방치 길 앞에 반대 돌기 자기장 행성 = S자.
#  링 끔(SGR_STEP→0)으로 L=0 경로만 본다. 후보 칸 = 기본 (A,N) 중 같은 A에서 N 연속 ≥ NRUN이 닿고, 방치·톡(N ≤ 4)·
#  자기장 행성 능력 무효·중력 끔은 안 닿고, 마그네타 능력 무효(지름길)로 닿는 (A,N) 수 ≥ SC × 기본 수(첫 단계 지름길 조건).
#  좋은 A가 모두 마그네타 영역에 들기 전(방치 길 영역 진입 프레임 이하) = 판단 ② 꺾이기 전 속도.
#  사용: python t94g.py <seed> <수>  → 줄마다 칸 수 + 칸 예 + 배치 json. 확정은 t94x(링 켬).
import os, sys, json, numpy as np
import sim20
from sim20 import run, MGR_MARGIN
from sim9 import PLANET
from sim12 import MAG_MARGIN
sim20.SGR_STEP = 1e-6
C = 24; NX, NY = 48, 27; R = 44.0; k = int(np.ceil(R/C))
DISK = [(dy, dx) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if np.hypot(dx, dy)*C <= R]
As = np.arange(0, 121, 10); NST = 4; Ns = np.arange(0, 61, NST)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
NRUN = int(os.environ.get('NRUN', 12)); SC = float(os.environ.get('SC', 1.0)); MGRMIN = int(os.environ.get('MGRMIN', 15)); BEND = float(os.environ.get('BEND', 30)); CLEAR = float(os.environ.get('CLEAR', 45))


def with_item(lay, k, it):
    pl = [dict(p) for p in lay['planets']]; pl[k]['item'] = it
    return dict(lay, planets=pl)


def cover(lay, **kw):
    o = run(lay, AA, AA + NN, L=0, maxf=900, trace=True, **kw)
    V = np.zeros((len(AA), NY, NX), bool); dead = o['fr']
    for f, (x, y, *_) in enumerate(o['tr']):
        alive = (dead == 0) | (f < dead - 1)
        ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C); idx = np.where(ins)[0]
        V[idx, (y[idx]//C).astype(int), (x[idx]//C).astype(int)] = True
    D = np.zeros_like(V)
    for dy, dx in DISK: D |= np.roll(np.roll(V, dy, 1), dx, 2)
    return D.reshape(len(AA), -1), o


def zone_entry(lay):
    m = lay['planets'][0]; zr = PLANET[m['cls']][0] + MGR_MARGIN
    o = run(lay, [0], [0], L=0, maxf=600, trace=True)
    for f, (x, y, *_) in enumerate(o['tr']):
        if np.hypot(x[0] - m['p'][0], y[0] - m['p'][1]) < zr: return f, o
    return None, o


def score(lay):
    E, o0 = zone_entry(lay)
    if E is None or E < 25: return []
    M, o = cover(lay)
    M &= (o['mgr_f'] >= MGRMIN)[:, None]  # 진짜 꺾임(영역 안 MGRMIN프레임 이상)만 센다
    q = lay['planets'][1]; qb = PLANET[q['cls']][0]; dmin = np.full(len(AA), 1e9); dead = o['fr']
    for f, (x, y, *_) in enumerate(o['tr']):
        al = (dead == 0) | (f < dead - 1); dmin = np.where(al, np.minimum(dmin, np.hypot(x - q['p'][0], y - q['p'][1])), dmin)
    M &= (dmin >= qb + CLEAR)[:, None]  # 자기장 행성 몸체를 스치는 길(혼돈)은 세지 않는다
    if not M.any(): return []
    bad = cover(with_item(lay, 1, 'ability_off'))[0].any(0) | cover(lay, grav=False)[0].any(0)
    Moff = cover(with_item(lay, 0, 'ability_off'))[0]
    M3 = M.reshape(len(As), len(Ns), -1)
    bad |= M3[:, 0].any(0) | M3[:, 1].any(0)
    cur = np.zeros((len(As), M.shape[1]), int); mx = cur.copy()
    for j in range(len(Ns)): cur = np.where(M3[:, j], cur + 1, 0); mx = np.maximum(mx, cur)
    goodA = (mx*NST >= NRUN) & ~bad[None, :]
    good = goodA.any(0) & ~goodA[As > E - 5].any(0)
    nb = M.sum(0); no = Moff.sum(0)
    cells = []
    for c in np.where(good & (no >= SC*nb))[0]:
        x, y = (c % NX)*C + 12, (c//NX)*C + 12
        if not (70 < x < 1080 and 70 < y < 580) or (x > 560 and y > 470) or (x < 380 and y < 130): continue
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < 110 for p in lay['planets']): continue
        cells.append((x, y, int(nb[c]), int(no[c])))
    return cells


def gen(rng):
    y0 = float(rng.uniform(150, 500)); v0 = float(rng.uniform(70, 190))
    mc = int(rng.integers(0, 2)); mb = PLANET[mc][0]
    side = int(rng.choice([-1, 1]))  # +1 = 마그네타가 길 아래(화면 y 큼)
    mx = float(rng.uniform(280, 520)); my = y0 + side*float(rng.uniform(mb + 10, mb + 60))
    spin = -side  # 바깥으로 꺾임(아래 마그네타 → 반시계 = 위로)
    lay = dict(fuel=1.0, ship=[90, round(y0)], v0=[round(v0), 0],
               planets=[dict(cls=mc, p=[round(mx), round(my)], ab='magnetar', spin=spin, phase=0.0)], G=None, star=None)
    o = run(lay, [0], [0], L=0, maxf=500, trace=True)
    if o['res'][0] not in (0, 4): return None  # 방치 길이 마그네타에 안 부딪힘(4 = 맵 밖)
    pts = [(x[0], y[0], vx[0], vy[0]) for (x, y, vx, vy, _) in o['tr']]
    # 영역을 나온 뒤 첫 점
    zr = mb + MGR_MARGIN; inz = False; ex = None
    for i, (x, y, vx, vy) in enumerate(pts):
        d = np.hypot(x - mx, y - my)
        if d < zr: inz = True
        elif inz: ex = i; break
    if ex is None: return None
    x, y, vx, vy = pts[ex]; sp = np.hypot(vx, vy); ux, uy = vx/sp, vy/sp
    if np.degrees(np.arccos(np.clip(ux, -1, 1))) < BEND: return None  # 방치 길 꺾임 각
    pc = int(rng.integers(0, 3)); pb = PLANET[pc][0]
    dist = float(rng.uniform(180, 360)); off = float(rng.choice([-1, 1])*rng.uniform(pb + 20, pb + MAG_MARGIN + 30))
    px = x + ux*dist - uy*off; py = y + uy*dist + ux*off
    if np.hypot(px - mx, py - my) < zr + pb + MAG_MARGIN + 5: return None
    if not (60 < px < 1100 and 60 < py < 600) or (px > 540 and py > 450): return None
    lay['planets'].append(dict(cls=pc, p=[round(px), round(py)], ab='mag', spin=-spin))
    return lay


def gen2(rng):
    # GEN=2: 자기장 행성을 마그네타 켬 방치 길(바깥으로 꺾임)과 무효 방치 길(중력으로 안쪽) 사이에 둔다 → 두 길이 영역 양쪽을
    #  지나 행성 뒤에서 모인다(지름길 = 무효로도 같은 Goal 근처).
    y0 = float(rng.uniform(150, 500)); v0 = float(rng.uniform(70, 190))
    mc = int(rng.integers(0, 2)); mb = PLANET[mc][0]
    side = int(rng.choice([-1, 1]))
    mx = float(rng.uniform(280, 520)); my = y0 + side*float(rng.uniform(mb + 35, mb + 85))
    lay = dict(fuel=1.0, ship=[90, round(y0)], v0=[round(v0), 0],
               planets=[dict(cls=mc, p=[round(mx), round(my)], ab='magnetar', spin=-side, phase=0.0)], G=None, star=None)
    nb = N0 = int(rng.integers(0, 31)); A0 = int(rng.integers(0, 40))
    ob = run(lay, [A0], [A0 + N0], L=0, maxf=500, trace=True); oo = run(with_item(lay, 0, 'ability_off'), [A0], [A0 + N0], L=0, maxf=500, trace=True)
    if ob['res'][0] not in (0, 4) or oo['res'][0] not in (0, 4): return None
    D = float(rng.uniform(200, 340))
    def at(o):
        n = int(o['fr'][0]) - 1 if o['fr'][0] else len(o['tr'])
        far = False
        for k in range(n):
            d = np.hypot(o['tr'][k][0][0] - mx, o['tr'][k][1][0] - my)
            if d < mb + MGR_MARGIN + 20: far = True
            if far and d >= D: return o['tr'][k][0][0], o['tr'][k][1][0]
        return None
    pb_ = at(ob); po_ = at(oo)
    if pb_ is None or po_ is None: return None
    (bx, by), (ox, oy) = pb_, po_
    sep = np.hypot(bx - ox, by - oy)
    pc = int(rng.integers(0, 3)); pb = PLANET[pc][0]; zr = pb + MAG_MARGIN
    if sep < 2*(pb + 30) or sep > 2*zr: return None
    t = float(rng.uniform(0.35, 0.65)); px = bx + (ox - bx)*t; py = by + (oy - by)*t
    if np.hypot(px - mx, py - my) < mb + MGR_MARGIN + zr + 5: return None
    if not (60 < px < 1100 and 60 < py < 600): return None
    lay['planets'].append(dict(cls=pc, p=[round(px), round(py)], ab='mag', spin=int(rng.choice([-1, 1])) if os.environ.get('ANYSPIN') else side))
    return lay


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2])
    for _ in range(n):
        lay = gen2(rng) if os.environ.get('GEN') == '2' else gen(rng)
        if lay is None: continue
        cs = score(lay)
        if cs:
            cs.sort(key=lambda c: -c[2])
            print(len(cs), cs[:3], json.dumps(lay), flush=True)
