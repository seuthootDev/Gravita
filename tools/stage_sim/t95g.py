# T95 Stage 54 배치 생성(sim21): 출발 → 지자기 폭풍(반주기 2.5초 = SGR 주기 300) → 마그네타(바깥 꺾임) → Goal 칸, 폭풍 곁 Plain 행성.
#  L(출발 프레임, 0~299 STEPL) × A(출발 뒤 밀기 시작) × N(길이)을 shift 한 번의 run으로. 24px Goal 칸(반경 44 원판) 덮기.
#  칸 조건: 방치 WIN 0 · 출발 창(원형) ≥ 60 · 링 끔·폭풍 늘 초록에서 창이 각각 ≥ 30 더 넓음(두 박자 모두 창을 줄임) ·
#  폭풍 능력 무효 WIN 0 · 창 안 WIN 비율 ≤ RMAX(판단 ②) · 행성 중력 강화 WIN ≥ 2배 또는 방치 WIN(지름길).
#  사용: python t95g.py <seed> <수>  → 줄마다 [창, 칸 x, y, WIN, 강화 WIN, 비율] + 배치 json. 확정은 t95x.
import os, sys, json, numpy as np
import sim21
from sim21 import run, MGR_MARGIN
from sim9 import PLANET
C = 24; NX, NY = 48, 27; R = 44.0; k = int(np.ceil(R/C))
DISK = [(dy, dx) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if np.hypot(dx, dy)*C <= R]
STEPL = int(os.environ.get('STEPL', 10)); Ls = np.arange(0, 300, STEPL)
As = np.array([0, 15, 30, 50, 75]); MGRMIN = int(os.environ.get('MGRMIN', 15)); RMAX = float(os.environ.get('RMAX', 0.6))


def grid(nf):
    Ns = np.unique(np.r_[0, 2, np.linspace(0, nf, 7).round().astype(int)])
    LL, AA, NN = np.meshgrid(Ls, As, Ns, indexing='ij')
    return Ns, LL.ravel(), AA.ravel(), NN.ravel()


def with_item(lay, k, it):
    pl = [dict(p) for p in lay['planets']]; pl[k]['item'] = it
    return dict(lay, planets=pl)


def cover(lay, LL, AA, NN, **kw):
    kw = dict(kw); kw.pop('mgr', None)
    o = run(lay, AA, AA + NN, L=0, maxf=800, trace=True, shift=LL, **kw)
    V = np.zeros((len(AA), NY, NX), bool); dead = o['fr']
    for f, (x, y, *_) in enumerate(o['tr']):
        alive = (dead == 0) | (f < dead - 1)
        ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C); idx = np.where(ins)[0]
        V[idx, (y[idx]//C).astype(int), (x[idx]//C).astype(int)] = True
    D = np.zeros_like(V)
    for dy, dx in DISK: D |= np.roll(np.roll(V, dy, 1), dx, 2)
    D = D.reshape(len(AA), -1)
    if kw.get('mgr'): D &= (o['mgr_f'] >= MGRMIN)[:, None]
    return D


def circ(ok):
    n = len(ok)
    if ok.all(): return n
    b = r = 0
    for i in range(2*n):
        r = r + 1 if ok[i % n] else 0; b = max(b, min(r, n))
    return b


def score(lay):
    Ns, LL, AA, NN = grid(int(round(lay['fuel']*60))); sh = (len(Ls), len(As), len(Ns))
    M = cover(lay, LL, AA, NN, mgr=True).reshape(*sh, -1)
    M0 = cover(lay, LL, AA, NN).reshape(*sh, -1)
    idle = M0[:, :, 0].any((0, 1))
    cand = M.any((0, 1, 2)) & ~idle
    if not cand.any(): return []
    win = M.any((1, 2))  # (L, cell)
    wl = np.array([circ(win[:, c]) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    cand &= (wl >= 60) & (wl <= 255)
    if not cand.any(): return []
    s0 = sim21.SGR_STEP; sim21.SGR_STEP = 1e-6
    try: Mr = cover(lay, LL, AA, NN).reshape(*sh, -1)
    finally: sim21.SGR_STEP = s0
    g = lay['geo'][0]; Mg = cover(dict(lay, geo=[dict(g, flip=100.0, phase=0.0)]), LL, AA, NN).reshape(*sh, -1)
    Mo = cover(dict(lay, geo=[dict(g, item='ability_off')]), LL, AA, NN).reshape(*sh, -1)
    Mu = cover(with_item(lay, 1, 'gravity_up'), LL, AA, NN).reshape(*sh, -1)
    nb_ = M.reshape(len(LL), -1).sum(0)
    bad = (cover(with_item(lay, 0, 'ability_off'), LL, AA, NN).sum(0) > 0.25*nb_) | (cover(lay, LL, AA, NN, grav=False).sum(0) > 0.25*nb_) | Mo.reshape(len(LL), -1).any(0)
    out = []
    for c in np.where(cand)[0]:
        x, y = (c % NX)*C + 12, (c//NX)*C + 12
        if not (70 < x < 1080 and 70 < y < 580) or (x > 560 and y > 470) or (x < 380 and y < 130): continue
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < 110 for p in lay['planets']): continue
        if np.hypot(x - g['p'][0], y - g['p'][1]) < g['r'] + 30: continue  # Goal은 폭풍 커튼 밖
        if bad[c]: continue
        wr = circ(Mr[..., c].any((1, 2)))*STEPL; wg = circ(Mg[..., c].any((1, 2)))*STEPL
        if wr < wl[c] + 30 or wg < wl[c] + 30: continue
        W = M[..., c]; inw = W.any((1, 2)); ratio = W[inw][:, :, 1:].mean()
        if W[:, :, 1:3].any() or not W[:, 1:, -3:].any(): continue  # 톡(N = 2·연료/6) WIN 없음 · 연료 2/3 이상 WIN 있음(저장 해법 70~95%)
        if ratio > RMAX or ratio < 0.12: continue
        nu = int(Mu[..., c].sum()); nb = int(W.sum())
        if not (nu >= 2*nb or Mu[:, :, 0, c].any()): continue
        out.append((int(wl[c]), x, y, nb, nu, round(float(ratio), 2), int(wr), int(wg)))
    return out


def gen(rng):
    y0 = float(rng.uniform(150, 500)); v0 = float(rng.uniform(80, 190))
    gr = float(rng.uniform(70, 95)); gx = float(rng.uniform(230, 420)); gy = y0 + float(rng.uniform(-0.5, 0.5))*gr
    fuel = float(rng.choice([0.5, 0.75, 1.0]))
    geo = dict(p=[round(gx), round(gy)], r=round(gr), flip=2.5, phase=0.0)
    lay = dict(fuel=fuel, ship=[90, round(y0)], v0=[round(v0), 0], planets=[], geo=[dict(geo, flip=100.0)], G=None, star=None)
    o = run(lay, [0], [0], L=0, maxf=600, trace=True)
    pts = [(x[0], y[0], vx[0], vy[0]) for (x, y, vx, vy, _) in o['tr']]
    inz = False; ex = None
    for i, (x, y, vx, vy) in enumerate(pts):
        if np.hypot(x - gx, y - gy) < gr: inz = True
        elif inz: ex = i; break
    if ex is None: return None
    x, y, vx, vy = pts[ex]; sp = np.hypot(vx, vy); ux, uy = vx/sp, vy/sp
    if abs(np.degrees(np.arctan2(uy, ux))) < 20: return None
    mb = PLANET[0][0]; zr = mb + MGR_MARGIN; side = int(rng.choice([-1, 1]))
    d = float(rng.uniform(60, 240)); off = side*float(rng.uniform(mb + 10, mb + 60))
    mx = x + ux*d - uy*off; my = y + uy*d + ux*off
    if np.hypot(mx - gx, my - gy) < zr + gr + 10 or not (110 < mx < 1050 and 110 < my < 540): return None
    lay['planets'].append(dict(cls=0, p=[round(mx), round(my)], ab='magnetar', spin=-side, phase=float(rng.uniform(0, 5))))
    pc = int(rng.integers(0, 3)); pb = PLANET[pc][0]; ang = float(rng.uniform(0, 2*np.pi)); dd = gr + pb + float(rng.uniform(10, 90))
    px = gx + np.cos(ang)*dd; py = gy + np.sin(ang)*dd
    if not (70 < px < 1080 and 70 < py < 580) or np.hypot(px - mx, py - my) < zr + pb + 30 or np.hypot(px - 90, py - y0) < pb + 60: return None
    lay['planets'].append(dict(cls=pc, p=[round(px), round(py)]))  # 1번 = 폭풍 곁 Plain(지름길 강화 대상)
    lay['geo'] = [geo]
    return lay


def gen2(rng):
    # GEN=2: 출발 직선 옆 마그네타(바깥 꺾임, 53 틀) → 꺾인 방치 길 위에 지자기 폭풍 → Goal. Plain은 폭풍 곁.
    y0 = float(rng.uniform(150, 500)); v0 = float(rng.uniform(80, 190)); fuel = float(rng.choice([0.5, 0.75, 1.0]))
    mb = PLANET[0][0]; zr = mb + MGR_MARGIN; side = int(rng.choice([-1, 1]))
    mx = float(rng.uniform(260, 480)); my = y0 + side*float(rng.uniform(mb + 10, mb + 60))
    lay = dict(fuel=fuel, ship=[90, round(y0)], v0=[round(v0), 0], planets=[dict(cls=0, p=[round(mx), round(my)], ab='magnetar', spin=-side, phase=float(rng.uniform(0, 5)))], geo=[], G=None, star=None)
    s0 = sim21.SGR_STEP; sim21.SGR_STEP = 1e-6
    try: o = run(lay, [0], [0], L=0, maxf=600, trace=True)
    finally: sim21.SGR_STEP = s0
    if o['res'][0] not in (0, 4): return None
    pts = [(x[0], y[0], vx[0], vy[0]) for (x, y, vx, vy, _) in o['tr']]
    inz = False; ex = None
    for i, (x, y, vx, vy) in enumerate(pts):
        if np.hypot(x - mx, y - my) < zr: inz = True
        elif inz: ex = i; break
    if ex is None: return None
    x, y, vx, vy = pts[ex]; sp = np.hypot(vx, vy); ux, uy = vx/sp, vy/sp
    if np.degrees(np.arccos(np.clip(ux, -1, 1))) < 25: return None
    gr = float(rng.uniform(70, 95)); d = float(rng.uniform(gr + 20, gr + 200)); off = float(rng.uniform(-0.5, 0.5))*gr
    gx = x + ux*d - uy*off; gy = y + uy*d + ux*off
    if np.hypot(gx - mx, gy - my) < zr + gr + 10 or not (100 < gx < 1050 and 100 < gy < 550): return None
    lay['geo'] = [dict(p=[round(gx), round(gy)], r=round(gr), flip=2.5, phase=0.0)]
    pc = int(rng.integers(0, 3)); pb = PLANET[pc][0]; ang = float(rng.uniform(0, 2*np.pi)); dd = gr + pb + float(rng.uniform(10, 90))
    px = gx + np.cos(ang)*dd; py = gy + np.sin(ang)*dd
    if not (70 < px < 1080 and 70 < py < 580) or np.hypot(px - mx, py - my) < zr + pb + 30: return None
    lay['planets'].append(dict(cls=pc, p=[round(px), round(py)]))
    return lay


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2])
    for _ in range(n):
        lay = gen2(rng) if os.environ.get('GEN') == '2' else gen(rng)
        if lay is None: continue
        cs = score(lay)
        if cs:
            cs.sort(key=lambda c: -c[0]*min(c[4]/max(c[3], 1), 4))
            print(len(cs), cs[:3], json.dumps(lay), flush=True)
