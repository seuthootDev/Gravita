# T101 Stage 59 배치 생성(sim23): 출발 → 웜홀 입구 E → 출구 X(렌즈 안) → 출구 앞을 자이언트 제트 빔이 가로지름(주기 240, 켜짐 90)
#  → 곁 행성 P가 휘어 Goal 칸. 표 = L(출발 프레임, 자이언트 phase + L/60 위상 트릭, run을 L마다) × A(출발 뒤 밀기 시작) × N.
#  칸 조건: 방치·꾹·톡 WIN 0 · WIN A 띠 하나, 띠 시작 ≥ 출구 프레임 + 2(렌즈 안 밀기) · 출발 창(원형 240) 60~WLMAX ·
#  제트 끔 창 ≥ 창 + 30 · 웜홀 끔·중력 끔 ≤ 25% · 몸체 거리 ≥ 몸체 + CLEAR · 지름길(아이템) ≥ SC배 또는 방치 WIN.
#  사용: python t101g.py <seed> <초> → 줄마다 [점수, 창, 칸 x, y, WIN, 아이템, 배, a0, a1, 호, 끔 창, 출구f] + 배치 json. 확정은 t101c.
import os, sys, json, time, numpy as np
import sim23 as S
C = 24; NX, NY = 48, 27; R = 44.0; k = int(np.ceil(R/C))
DISK = [(dy, dx) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if np.hypot(dx, dy)*C <= R]
STEPL = int(os.environ.get('STEPL', 12)); Ls = np.arange(0, 240, STEPL)
AST = int(os.environ.get('AST', 3)); AMAX = int(os.environ.get('AMAX', 120)); As = np.arange(0, AMAX + 1, AST)
SC = float(os.environ.get('SC', 2.0)); ARC = float(os.environ.get('ARC', 240)); AW = int(os.environ.get('AW', 12)); AWMAX = int(os.environ.get('AWMAX', 50))
CLEAR = float(os.environ.get('CLEAR', 20)); WLMAX = int(os.environ.get('WLMAX', 200)); MAXF = int(os.environ.get('MAXF', 700))
ITEMS = [(kk, it) for kk in (0, 1) for it in ('gravity_up', 'gravity_down', 'gravity_off', 'gravity_invert', 'ability_off')]


def grid(nf):
    Ns = np.unique(np.r_[0, 2, np.linspace(0, nf, 7).round().astype(int)])
    AA, NN = np.meshgrid(As, Ns, indexing='ij')
    return Ns, AA.ravel(), NN.ravel()


def with_item(lay, kk, it):
    pl = [dict(p) for p in lay['planets']]; pl[kk]['item'] = it
    return dict(lay, planets=pl)


def at_L(lay, L):
    pl = [dict(p) for p in lay['planets']]
    for p in pl:
        if p.get('ab') == 'giant': p['phase'] = round(p['phase'] + L/60.0, 4)
    return dict(lay, planets=pl)


def cover1(lay, AA, NN, clear=False, **kw):
    o = S.run(lay, AA, AA + NN, L=0, maxf=MAXF, trace=True, **kw)
    V = np.zeros((len(AA), NY, NX), bool); dead = o['fr']
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    al = np.arange(len(X))[:, None] < np.where(dead > 0, dead - 1, 10**6)[None, :]
    ins = al & (X >= 0) & (X < NX*C) & (Y >= 0) & (Y < NY*C)
    fi, ei = np.where(ins)
    V[ei, (Y[fi, ei]//C).astype(int), (X[fi, ei]//C).astype(int)] = True
    D = np.zeros_like(V)
    for dy, dx in DISK: D |= np.roll(np.roll(V, dy, 1), dx, 2)
    D = D.reshape(len(AA), -1)
    if clear:
        ok = np.ones(len(AA), bool)
        for p in lay['planets']:
            dm = np.where(al, np.hypot(X - p['p'][0], Y - p['p'][1]), 1e9).min(0); ok &= dm >= S.PLANET[p['cls']][0] + CLEAR
        D &= ok[:, None]
    return D


def cover(lay, AA, NN, Lset=None, **kw):
    Lset = Ls if Lset is None else Lset
    return np.stack([cover1(at_L(lay, L), AA, NN, **kw) for L in Lset])  # (L, AN, cells)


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


def score(lay, exf, IX, IY):
    nf = int(round(lay['fuel']*60)); Ns, AA, NN = grid(nf); sh = (len(Ls), len(As), len(Ns))
    M = cover(lay, AA, NN, clear=True).reshape(*sh, -1)
    M0 = cover(lay, AA, NN).reshape(*sh, -1)
    bad0 = M0[:, :, 0].any((0, 1)) | M0[:, 0, -1].any(0) | M0[:, :, 1].any((0, 1))
    cand = M.any((0, 1, 2)) & ~bad0
    early = M0[:, As < exf + 2].any((0, 1, 2)); cand &= ~early
    n0_ = M0.reshape(-1, M0.shape[-1]).sum(0); nm_ = M.reshape(-1, M.shape[-1]).sum(0); cand &= n0_ <= 1.3*nm_
    if not cand.any(): return []
    win = M.any((1, 2))
    wl = np.array([circ(win[:, c]) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    cand &= (wl >= 60) & (wl <= WLMAX)
    if not cand.any(): return []
    Mj = cover1(lay, AA, NN, jet_on=False).sum(0)
    Mw = cover1(lay, AA, NN, worm_on=False).sum(0)
    Mg = cover1(lay, AA, NN, grav=False).sum(0)
    nL = M.reshape(len(Ls), -1, M.shape[-1]).sum(1).mean(0)  # L 하나 평균 WIN 수
    pre = []
    for c in np.where(cand)[0]:
        x, y = (c % NX)*C + 12, (c//NX)*C + 12
        if not (70 < x < 1080 and 70 < y < 580): continue
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 60 for p in lay['planets']): continue
        if any(np.hypot(x - w['p'][0], y - w['p'][1]) < 80 for w in lay['worm']): continue
        if np.hypot(x - lay['ship'][0], y - lay['ship'][1]) < 160: continue
        if Mw[c] > 0.25*nL[c] or Mg[c] > 0.25*nL[c]: continue
        W = M[..., c]
        if not W[:, :, Ns >= 2*nf/3].any(): continue
        b = bands(As[W.any((0, 2))], AST)
        if len(b) != 1: continue
        a0, a1 = b[0]
        if a1 - a0 < AW or a1 - a0 > AWMAX or a1 >= len(IX): continue
        sp = np.c_[IX[a0:a1 + 1], IY[a0:a1 + 1]]; arc = float(np.hypot(*np.diff(sp, axis=0).T).sum()) if len(sp) > 1 else 0.0
        if arc > ARC: continue
        jl = 240 if Mj[c] > 0 else 0  # 제트 끔 = L 무관 → 닿으면 창 240
        if jl < wl[c] + 30: continue
        pre.append((c, x, y, a0, a1, arc))
    if not pre: return []
    cs = np.array([p[0] for p in pre]); nb = M.reshape(-1, M.shape[-1]).sum(0)[cs]
    no_ = np.zeros(len(cs)); best = np.full(len(cs), -1)
    for ii, (kk, it) in enumerate(ITEMS):
        Mi = cover(with_item(lay, kk, it), AA, NN, Lset=Ls[::2])[:, :, cs]
        r = Mi.reshape(-1, len(cs)).sum(0)*2/np.maximum(nb, 1)
        r = np.where(Mi[:, NN == 0].any((0, 1)), 99, r)
        upd = r > no_; no_ = np.where(upd, r, no_); best = np.where(upd, ii, best)
    out = []
    for j, (c, x, y, a0, a1, arc) in enumerate(pre):
        if no_[j] < SC: continue
        it = ITEMS[best[j]]
        sc = min(a1 - a0, 45)*2 + min(no_[j], 4)*15 + min(wl[c], 150)/3 + (15 if it == (0, 'gravity_down') else 0)
        out.append((round(float(sc)), int(wl[c]), x, y, int(nb[j]), it, round(float(no_[j]), 1), a0, a1, round(arc), exf))
    out.sort(key=lambda r: -r[0]); return out[:3]


def gen(rng):
    sx, sy = rng.uniform([80, 80], [1070, 570]); ang = rng.uniform(0, 2*np.pi); spd = rng.uniform(150, 260)
    u = np.array([np.cos(ang), np.sin(ang)]); d = rng.uniform(110, 200); E = np.array([sx, sy]) + u*d
    if not (60 < E[0] < 1090 and 60 < E[1] < 590): return None
    X = rng.uniform([150, 120], [1000, 530])
    if np.hypot(*(X - E)) < 300 or np.hypot(X[0] - sx, X[1] - sy) < 250: return None
    fuel = float(rng.choice([0.5, 0.75, 1.0]))
    lay = dict(fuel=fuel, ship=[round(sx), round(sy)], v0=[round(u[0]*spd), round(u[1]*spd)], planets=[], G=None, star=None,
               worm=[dict(p=(round(E[0]), round(E[1])), partner=1, off=(0, 0)), dict(p=(round(X[0]), round(X[1])), partner=0, off=(0, 0))])
    o = S.run(lay, [0], [0], L=0, maxf=400, trace=True)
    if o['warped'][0] < 1: return None
    xs = np.array([t[0][0] for t in o['tr']]); ys = np.array([t[1][0] for t in o['tr']])
    exf = int(np.argmax(np.hypot(xs - X[0], ys - X[1]) < 3))
    # 자이언트: 출구 뒤 tq 프레임 자리 Q 옆, 빔이 Q를 향함
    tq = exf + int(rng.integers(15, 60))
    if tq >= len(xs): return None
    Q = np.array([xs[tq], ys[tq]]); n_ = np.array([-u[1], u[0]])*rng.choice([-1, 1])
    cj = int(rng.choice([0, 1])); bj = S.PLANET[cj][0]; J = Q + n_*rng.uniform(bj + 50, S.PLANET[cj][1]*0.8)
    dirj = np.degrees(np.arctan2(*(Q - J)[::-1]))
    # 곁 행성 P: 출구 뒤 더 먼 자리, 길 옆
    tp = tq + int(rng.integers(20, 70)); cp = int(rng.choice([1, 2]))
    if tp >= len(xs): return None
    Pq = np.array([xs[tp], ys[tp]]); side = rng.choice([-1, 1]); P = Pq + np.array([-u[1], u[0]])*side*rng.uniform(S.PLANET[cp][0] + 25, S.PLANET[cp][1]*0.7)
    for B_ in (J, P):
        if not (80 < B_[0] < 1070 and 80 < B_[1] < 570): return None
    if np.hypot(*(J - P)) < S.PLANET[cj][0] + S.PLANET[cp][0] + 60: return None
    for w in lay['worm']:
        for B_, cc in ((J, cj), (P, cp)):
            if np.hypot(B_[0] - w['p'][0], B_[1] - w['p'][1]) < S.PLANET[cc][0] + 50: return None
    if np.hypot(J[0] - sx, J[1] - sy) < 150 or np.hypot(P[0] - sx, P[1] - sy) < 150: return None
    lay['planets'] = [dict(cls=cp, p=[round(P[0]), round(P[1])]),
                      dict(cls=cj, p=[round(J[0]), round(J[1])], ab='giant', dir=round(float(dirj)), phase=round(float(rng.uniform(0, 4)), 2))]
    o = S.run(lay, [0], [0], L=0, maxf=MAXF, trace=True, jet_on=False)
    if o['warped'][0] < 1: return None
    IX = np.array([t[0][0] for t in o['tr']]); IY = np.array([t[1][0] for t in o['tr']])
    return lay, exf, IX, IY


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); kk = 0
    while time.time() - t0 < secs:
        g = gen(rng)
        if g is None: continue
        kk += 1; cs = score(*g)
        if cs: print(cs, json.dumps(g[0]), flush=True)
    print('n', kk, 'time', round(time.time() - t0, 1))
