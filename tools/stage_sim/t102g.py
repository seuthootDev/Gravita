# T102 Stage 60 배치 생성(sim26): 출발(행성 P 영향권 안에서 휘며) → 곁 FRB 파면(출발 박자) → 렌즈 자리(호 위 밀기 시작 A) → 마그네타 꺾임 → 은하수 길 입구 칸.
#  t100g(Stage 58) 틀 + 큰 맵 퍼즐 영역(1500×900) + FRB. L = 스칼라 출발 프레임(run마다, 0~899 = FRB 180 × SGR 300 한 바퀴, STEPL 간격).
#  표 = L × A(출발 뒤 밀기 시작) × N(길이). 24px 칸, 반경 38 원판(은하수 길 탑승 = GATE_R + REACH) 덮기.
#  칸 조건: 방치·꾹·톡 WIN 0 · A 띠 하나(a0 ≥ AMIN, 폭 AW~AWMAX) · 출발 창(원형) ≥ 60, ≤ WLMAX · FRB 능력 무효 창 ≥ 창 + FRBW ·
#   WIN은 마그네타 영역 MGRMIN 이상 · 몸체 + CLEAR 밖 · 중력 끔 ≤ 25% · 연료 2/3 이상 WIN · 밀기 시작 호 ≤ ARC · 지름길(ITEMS) ≥ SC배.
#  사용: python t102g.py <seed> <초>  → 줄마다 [점수, 창, x, y, WIN, 지름길, 배, a0, a1, 호, FRB 무효 창] + 배치 json. 확정은 t102c.
import os, sys, json, time, numpy as np
import sim26 as S
C = 24; W_, H_ = 1500, 900; NX, NY = (W_ + C - 1)//C, (H_ + C - 1)//C; R = 38.0; k = int(np.ceil(R/C))
DISK = [(dy, dx) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if np.hypot(dx, dy)*C <= R]
STEPL = int(os.environ.get('STEPL', 15)); Ls = np.arange(0, 900, STEPL)
AST = int(os.environ.get('AST', 3)); AMAX = int(os.environ.get('AMAX', 120)); As = np.arange(0, AMAX + 1, AST)
AMIN = int(os.environ.get('AMIN', 20)); MGRMIN = int(os.environ.get('MGRMIN', 15)); SC = float(os.environ.get('SC', 2.0)); ARC = float(os.environ.get('ARC', 260))
AW = int(os.environ.get('AW', 12)); AWMAX = int(os.environ.get('AWMAX', 45)); CLEAR = float(os.environ.get('CLEAR', 20)); WLMAX = int(os.environ.get('WLMAX', 600))
FRBW = int(os.environ.get('FRBW', 60)); MAXF = int(os.environ.get('MAXF', 900)); XMIN = int(os.environ.get('XMIN', 950))
WB = [0, 0, W_, H_]
STAT = {}


def _st(k):
    STAT[k] = STAT.get(k, 0) + 1
# 지름길 후보: (천체 번호, 아이템). 0 = P, 1 = FRB, 2 = 마그네타. 55 보상 남은 약화·강화·무효 + 제거.
ITEMS = [(0, 'gravity_up'), (0, 'gravity_down'), (0, 'gravity_off'), (1, 'gravity_down'), (1, 'gravity_up'),
         (2, 'ability_off'), (2, 'gravity_down'), (2, 'gravity_up'), (2, 'gravity_off')]


def grid(nf):
    Ns = np.unique(np.r_[0, 2, np.linspace(0, nf, 7).round().astype(int)])
    AA, NN = (v.ravel() for v in np.meshgrid(As, Ns, indexing='ij'))
    return Ns, AA, NN


def with_item(lay, kk, it):
    pl = [dict(p) for p in lay['planets']]; pl[kk]['item'] = it
    return dict(lay, planets=pl)


def cover(lay, AA, NN, mgr=False, **kw):
    """(len(Ls), len(AA), 칸) 덮기."""
    out = np.zeros((len(Ls), len(AA), NY*NX), bool); mg = np.zeros((len(Ls), len(AA)), int)
    for li, L in enumerate(Ls):
        L = int(L)
        o = S.run(lay, L + AA, L + AA + NN, L=L, maxf=L + MAXF, trace=True, **kw)
        V = np.zeros((len(AA), NY, NX), bool); dead = o['fr'] - L
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
        al = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, dead - 1, 10**6)[None, :]
        ins = al & (X >= 0) & (X < NX*C) & (Y >= 0) & (Y < NY*C)
        fi, ei = np.nonzero(ins)
        V[ei, (Y[fi, ei]//C).astype(int), (X[fi, ei]//C).astype(int)] = True
        D = np.zeros_like(V)
        for dy, dx in DISK: D |= np.roll(np.roll(V, dy, 1), dx, 2)
        D = D.reshape(len(AA), -1)
        if mgr:
            ok = o['mgr_f'] >= MGRMIN
            for p in lay['planets']:
                dm = np.where(al, np.hypot(X - p['p'][0], Y - p['p'][1]), 1e9).min(0); ok &= dm >= S.PLANET[p['cls']][0] + CLEAR
            D &= ok[:, None]
        out[li] = D
    return out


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
    nf = int(round(lay['fuel']*60)); Ns, AA, NN = grid(nf); nA, nN = len(As), len(Ns)
    M0 = cover(lay, AA, NN)  # (L, e, c)
    M04 = M0.reshape(len(Ls), nA, nN, -1)
    bad0 = M04[:, :, 0].any((0, 1)) | M04[:, 0, -1].any(0) | M04[:, :, 1].any((0, 1)) | M04[:, As < AMIN - 3].any((0, 1, 2))
    cx = (np.arange(NX*NY) % NX)*C + 12; cy = (np.arange(NX*NY)//NX)*C + 12
    cand = M0.any((0, 1)) & ~bad0 & (cx >= XMIN) & (cx < W_ - 40) & (cy > 70) & (cy < H_ - 70)
    if not cand.any(): _st('none0'); return []
    M = cover(lay, AA, NN, mgr=True); cand &= M.any((0, 1))
    if not cand.any(): _st('mgr'); return []
    M4 = M.reshape(len(Ls), nA, nN, -1)
    win = M.any(1)
    wl = np.array([circ(win[:, c]) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    STAT.setdefault('wls', []).append(sorted(set(wl[cand].tolist()))[-3:])
    cand &= (wl >= 60) & (wl <= WLMAX)
    if not cand.any(): _st('wl'); return []
    Mf = cover(with_item(lay, 1, 'ability_off'), AA, NN).any(1)
    wf = np.array([circ(Mf[:, c]) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    cand &= wf >= wl + FRBW
    if not cand.any(): _st('frb'); return []
    nb_ = M.sum((0, 1)); no_ = np.zeros(len(nb_)); best = np.full(len(nb_), -1)
    idle_n = NN == 0
    for ii, (kk, it) in enumerate(ITEMS):
        Mi = cover(with_item(lay, kk, it), AA, NN)
        r = Mi.sum((0, 1))/np.maximum(nb_, 1); r = np.where(Mi[:, idle_n].any((0, 1)), 99, r)
        upd = r > no_; no_ = np.where(upd, r, no_); best = np.where(upd, ii, best)
    cand &= no_ >= SC
    if not cand.any(): _st('item'); return []
    Mg = cover(lay, AA, NN, grav=False).sum((0, 1))
    idle = S.run(lay, [0], [0], L=0, maxf=600, trace=True)
    IX = np.array([t[0][0] for t in idle['tr']]); IY = np.array([t[1][0] for t in idle['tr']])
    out = []
    for c in np.where(cand)[0]:
        x, y = int(cx[c]), int(cy[c])
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']): _st('f_near'); continue
        if Mg[c] > float(os.environ.get('GOFF', 0.25))*nb_[c]: _st('f_grav'); continue
        Wc = M4[..., c]
        nmax = int(Ns[Wc.any((0, 1))].max())
        b = bands(As[Wc.any((0, 2))], 2*AST)
        if len(b) != 1 or b[0][0] < AMIN: _st('f_band%d' % len(b)); continue
        a0, a1 = b[0]
        if a1 - a0 < AW or a1 - a0 > AWMAX or a1 >= len(IX): _st('f_aw'); continue
        sp = np.c_[IX[a0:a1 + 1], IY[a0:a1 + 1]]; arc = float(np.hypot(*np.diff(sp, axis=0).T).sum()) if len(sp) > 1 else 0.0
        if arc > ARC: _st('f_arc'); continue
        sc = min(a1 - a0, 45)*2 + min(no_[c], 4)*15 + min(wl[c], 300)/6 + (10 if ITEMS[best[c]][1] in ('gravity_down', 'gravity_up', 'ability_off') else 0)
        out.append((round(float(sc)), int(wl[c]), x, y, int(nb_[c]), ITEMS[best[c]], round(float(no_[c]), 1), a0, a1, round(arc), int(wf[c]), 'nmax', nmax, nf))
    out.sort(key=lambda r: -r[0]); return out[:3]


def gen(rng):
    cp = int(rng.choice([1, 2])); bp, Rp, st = S.PLANET[cp][:3]
    pp = rng.uniform([350, 250], [950, 650])
    r0 = rng.uniform(bp + 50, Rp*0.95); th = rng.uniform(0, 2*np.pi)
    sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)])
    if not (60 < sx < W_ - 60 and 60 < sy < H_ - 60): return None
    vc = np.sqrt(st/r0); spd = vc*rng.uniform(0.75, 1.25); dirn = rng.choice([-1, 1]); tilt = rng.uniform(-0.5, 0.3)
    t = np.array([-np.sin(th), np.cos(th)])*dirn; rad = np.array([np.cos(th), np.sin(th)])
    v = (t*np.cos(tilt) + rad*np.sin(tilt))*spd
    fuel = float(rng.choice([0.5, 0.75, 1.0])); nf = int(round(fuel*60))
    lay = dict(fuel=fuel, ship=[round(sx), round(sy)], v0=[round(v[0]), round(v[1])], wb=WB,
               planets=[dict(cls=cp, p=[round(pp[0]), round(pp[1])])], G=None, star=None)
    o = S.run(lay, [0], [0], L=0, maxf=300, trace=True)
    pts = [(x[0], y[0], vx[0], vy[0]) for (x, y, vx, vy, _) in o['tr']]
    end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(pts)
    i = int(rng.integers(8, 45))
    if i >= end: return None
    x, y, vx, vy = pts[i]; spv = np.hypot(vx, vy); ux, uy = vx/spv, vy/spv
    cf = int(rng.choice([0, 1])); bf, Rf = S.PLANET[cf][:2]; side = int(rng.choice([-1, 1]))
    off = side*float(rng.uniform(Rf*float(os.environ.get('FO0', 0.6)), Rf*float(os.environ.get('FO1', 0.92)))); fx, fy = x - uy*off, y + ux*off
    if not (80 < fx < W_ - 80 and 80 < fy < H_ - 80) or np.hypot(fx - pp[0], fy - pp[1]) < bp + bf + 80: return None
    if np.hypot(fx - sx, fy - sy) < bf + 30: return None
    lay['planets'].append(dict(cls=cf, p=[round(fx), round(fy)], ab='frb', phase=round(float(rng.uniform(0, 3)), 2)))
    a = int(rng.integers(AMIN, 90)); n = int(rng.choice([nf, nf*2//3]))
    o = S.run(lay, [a], [a + n], L=0, maxf=700, trace=True)
    pts = [(x[0], y[0], vx[0], vy[0]) for (x, y, vx, vy, _) in o['tr']]
    end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(pts)
    dd = int(rng.integers(10, 80)); i = a + n + dd
    if i >= min(end, len(pts)): return None
    x, y, vx, vy = pts[i]; spv = np.hypot(vx, vy); ux, uy = vx/spv, vy/spv
    mb = S.PLANET[0][0]; zr = mb + S.MGR_MARGIN; side = int(rng.choice([-1, 1]))
    off = side*float(rng.uniform(mb + 10, mb + 60)); mx = x - uy*off; my = y + ux*off
    if not (110 < mx < W_ - 110 and 110 < my < H_ - 110): return None
    for p in lay['planets']:
        if np.hypot(mx - p['p'][0], my - p['p'][1]) < zr + S.PLANET[p['cls']][0] + 40: return None
    lay['planets'].append(dict(cls=0, p=[round(mx), round(my)], ab='magnetar', spin=-side, phase=round(float(rng.uniform(0, 5)), 2)))
    return lay


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); kk = 0
    while time.time() - t0 < secs:
        lay = gen(rng)
        if lay is None: continue
        kk += 1; cs = score(lay)
        if cs: print(cs, json.dumps(lay), flush=True)
    print(STAT)
    print('n', kk, 'time', round(time.time() - t0, 1))
