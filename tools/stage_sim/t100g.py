# T100 Stage 58 배치 생성(sim23): 출발(행성 P 영향권 안에서 휘며) → 렌즈 자리(호 위 밀기 시작 A) → 마그네타(바깥 꺾임) → Goal 칸.
#  표 = L(출발 프레임 0~299, STEPL, shift 한 run) × A(출발 뒤 밀기 시작) × N(길이). 24px Goal 칸(반경 44 원판) 덮기.
#  칸 조건: 방치·꾹(A0 끝까지)·톡 WIN 0 · WIN A 띠 하나, a0 ≥ AMIN · 출발 창(원형) 60~255 · 링 끔 창 ≥ 창 + 30 ·
#  WIN은 마그네타 영역 MGRMIN프레임 이상 · 마그네타 능력 무효 WIN ≥ SC × 기본(지름길) · 중력 끔 ≤ 25% · 연료 2/3 이상 WIN 있음 ·
#  밀기 시작 자리(방치 궤적 a0~a1) 호 길이 ≤ ARC(렌즈가 덮음).
#  사용: python t100g.py <seed> <초>  → 줄마다 [점수, 창, 칸 x, y, WIN, 무효 WIN, a0, a1, 호] + 배치 json. 확정은 t100c.
import os, sys, json, time, numpy as np
import sim23 as S
C = 24; NX, NY = 48, 27; R = 44.0; k = int(np.ceil(R/C))
DISK = [(dy, dx) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if np.hypot(dx, dy)*C <= R]
STEPL = int(os.environ.get('STEPL', 10)); Ls = np.arange(0, 300, STEPL)
AST = int(os.environ.get('AST', 3)); AMAX = int(os.environ.get('AMAX', 120)); As = np.arange(0, AMAX + 1, AST)
AMIN = int(os.environ.get('AMIN', 20)); MGRMIN = int(os.environ.get('MGRMIN', 15)); SC = float(os.environ.get('SC', 2.0)); ARC = float(os.environ.get('ARC', 240))
AW = int(os.environ.get("AW", 12)); AWMAX = int(os.environ.get("AWMAX", 45)); CLEAR = float(os.environ.get('CLEAR', 20)); BYP = float(os.environ.get('BYP', 1.3)); WLMAX = int(os.environ.get('WLMAX', 220))


ITEMS = [(1, 'ability_off')] + [(k, it) for k in (0, 1) for it in ('gravity_up', 'gravity_down', 'gravity_off', 'gravity_invert')]


def grid(nf):
    Ns = np.unique(np.r_[0, 2, np.linspace(0, nf, 7).round().astype(int)])
    LL, AA, NN = np.meshgrid(Ls, As, Ns, indexing='ij')
    return Ns, LL.ravel(), AA.ravel(), NN.ravel()


def with_item(lay, k, it):
    pl = [dict(p) for p in lay['planets']]; pl[k]['item'] = it
    return dict(lay, planets=pl)


def cover(lay, LL, AA, NN, mgr=False, **kw):
    o = S.run(lay, AA, AA + NN, L=0, maxf=800, trace=True, shift=LL, **kw)
    V = np.zeros((len(AA), NY, NX), bool); dead = o['fr']
    for f, (x, y, *_) in enumerate(o['tr']):
        alive = (dead == 0) | (f < dead - 1)
        ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C); idx = np.where(ins)[0]
        V[idx, (y[idx]//C).astype(int), (x[idx]//C).astype(int)] = True
    D = np.zeros_like(V)
    for dy, dx in DISK: D |= np.roll(np.roll(V, dy, 1), dx, 2)
    D = D.reshape(len(AA), -1)
    if mgr:
        ok = o['mgr_f'] >= MGRMIN
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
        al = np.arange(len(X))[:, None] < np.where(dead > 0, dead - 1, 10**6)[None, :]
        for p in lay['planets']:
            dm = np.where(al, np.hypot(X - p['p'][0], Y - p['p'][1]), 1e9).min(0); ok &= dm >= S.PLANET[p['cls']][0] + CLEAR
        D &= ok[:, None]
    return D


def circ(ok):
    n = len(ok)
    if ok.all(): return n
    b = r = 0
    for i in range(2*n):
        r = r + 1 if ok[i % n] else 0; b = max(b, min(r, n))
    return b


def bands(a, gap):
    r = np.unique(a)
    if len(r) == 0: return []
    out = []; s = p = int(r[0])
    for x in r[1:]:
        x = int(x)
        if x > p + gap: out.append((s, p)); s = x
        p = x
    out.append((s, p)); return out


def score(lay):
    nf = int(round(lay['fuel']*60)); Ns, LL, AA, NN = grid(nf); sh = (len(Ls), len(As), len(Ns))
    M = cover(lay, LL, AA, NN, mgr=True).reshape(*sh, -1)
    M0 = cover(lay, LL, AA, NN).reshape(*sh, -1)
    bad0 = M0[:, :, 0].any((0, 1)) | M0[:, 0, -1].any(0) | M0[:, :, 1].any((0, 1))
    cand = M.any((0, 1, 2)) & ~bad0
    nm_ = M.reshape(len(LL), -1).sum(0); n0_ = M0.reshape(len(LL), -1).sum(0); cand &= n0_ <= BYP*nm_
    early = M0[:, As < AMIN - 3].any((0, 1, 2)); cand &= ~early
    if not cand.any(): return []
    win = M.any((1, 2))
    wl = np.array([circ(win[:, c]) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    cand &= (wl >= 60) & (wl <= WLMAX)
    if not cand.any(): return []
    nb_ = M.reshape(len(LL), -1).sum(0); no_ = np.zeros_like(nb_, dtype=float); best = np.full(len(nb_), -1)
    for ii, (kk, it) in enumerate(ITEMS):
        Mi = cover(with_item(lay, kk, it), LL, AA, NN).reshape(len(LL), -1)
        r = Mi.sum(0)/np.maximum(nb_, 1); r = np.where(Mi[np.asarray(NN) == 0].any(0), 99, r)  # 방치 WIN = 판단 사라짐
        upd = r > no_; no_ = np.where(upd, r, no_); best = np.where(upd, ii, best)
    cand &= no_ >= SC
    if not cand.any(): return []
    s0 = S.SGR_STEP; S.SGR_STEP = 1e-6
    try: Mr = cover(lay, LL, AA, NN).reshape(*sh, -1)
    finally: S.SGR_STEP = s0
    Mg = cover(lay, LL, AA, NN, grav=False).reshape(len(LL), -1).sum(0)
    idle = S.run(lay, [0], [0], L=0, maxf=600, trace=True)
    IX = np.array([t[0][0] for t in idle['tr']]); IY = np.array([t[1][0] for t in idle['tr']])
    out = []
    for c in np.where(cand)[0]:
        x, y = (c % NX)*C + 12, (c//NX)*C + 12
        if not (70 < x < 1080 and 70 < y < 580): continue
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']): continue
        if np.hypot(x - lay['ship'][0], y - lay['ship'][1]) < 180: continue
        if Mg[c] > 0.25*nb_[c]: continue
        W = M[..., c]
        if not W[:, :, Ns >= 2*nf/3].any(): continue
        b = bands(As[W.any((0, 2))], AST)
        if len(b) != 1 or b[0][0] < AMIN: continue
        a0, a1 = b[0]
        if a1 - a0 < AW or a1 - a0 > AWMAX: continue
        if a1 >= len(IX): continue
        sp = np.c_[IX[a0:a1 + 1], IY[a0:a1 + 1]]; arc = float(np.hypot(*np.diff(sp, axis=0).T).sum()) if len(sp) > 1 else 0.0
        if arc > ARC: continue
        wr = circ(Mr[..., c].any((1, 2)))*STEPL
        if wr < wl[c] + 30: continue
        sc = min(a1 - a0, 45)*2 + min(no_[c], 4)*15 + min(wl[c], 150)/3 + (10 if ITEMS[best[c]] == (1, 'ability_off') else 0)
        out.append((round(float(sc)), int(wl[c]), x, y, int(nb_[c]), ITEMS[best[c]], round(float(no_[c]), 1), a0, a1, round(arc), int(wr)))
    out.sort(key=lambda r: -r[0]); return out[:3]


def gen(rng):
    cp = int(rng.choice([1, 2])); bp, Rp, st = S.PLANET[cp][:3]
    pp = rng.uniform([300, 180], [850, 470])
    r0 = rng.uniform(bp + 50, Rp*0.95); th = rng.uniform(0, 2*np.pi)
    sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)])
    if not (60 < sx < 1090 and 60 < sy < 590): return None
    vc = np.sqrt(st/r0); spd = vc*rng.uniform(0.7, 1.2); dirn = rng.choice([-1, 1]); tilt = rng.uniform(-0.5, 0.3)
    t = np.array([-np.sin(th), np.cos(th)])*dirn; rad = np.array([np.cos(th), np.sin(th)])
    v = (t*np.cos(tilt) + rad*np.sin(tilt))*spd
    fuel = float(rng.choice([0.5, 0.75, 1.0])); nf = int(round(fuel*60))
    lay = dict(fuel=fuel, ship=[round(sx), round(sy)], v0=[round(v[0]), round(v[1])], planets=[dict(cls=cp, p=[round(pp[0]), round(pp[1])])], G=None, star=None)
    a = int(rng.integers(AMIN, 90)); n = int(rng.choice([nf, nf*2//3]))
    o = S.run(lay, [a], [a + n], L=0, maxf=600, trace=True)
    pts = [(x[0], y[0], vx[0], vy[0]) for (x, y, vx, vy, _) in o['tr']]
    dd = int(rng.integers(10, 60)); i = a + n + dd
    end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(pts)
    if i >= min(end, len(pts)): return None
    x, y, vx, vy = pts[i]; spv = np.hypot(vx, vy); ux, uy = vx/spv, vy/spv
    mb = S.PLANET[0][0]; zr = mb + S.MGR_MARGIN; side = int(rng.choice([-1, 1]))
    off = side*float(rng.uniform(mb + 10, mb + 60))
    mx = x - uy*off; my = y + ux*off
    if not (110 < mx < 1050 and 110 < my < 540) or np.hypot(mx - pp[0], my - pp[1]) < zr + bp + 40: return None
    lay['planets'].append(dict(cls=0, p=[round(mx), round(my)], ab='magnetar', spin=-side, phase=round(float(rng.uniform(0, 5)), 2)))
    return lay


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        lay = gen(rng)
        if lay is None: continue
        k += 1; cs = score(lay)
        if cs: print(cs, json.dumps(lay), flush=True)
    print('n', k, 'time', round(time.time() - t0, 1))
