# T162d Stage 150 층 3 탐색(바탕 = t162d_g3.py 지도·층 1·2 재검). 단계: 묶음(● 맞음) -> ▲ 강착류 띠 -> 붕괴 웜홀 입구(살아남은 길이 모이는 칸)
#  -> 출구 A + 조석 거성(출구 A 뒤 스윙바이, 피날레 요소에서 500px 밖) -> 출구 B(블랙홀 곁, 지평선 >= 70%) · 검은 요정 + 출구 C(HEAT >= 50%)
#  -> 박자 ph(240f 중 출구 A 80f) 골라 거친 창 15~22%·방치 0. 끝에 crit(고운 L 창·띠·▲ 없이·웜홀 없이)·rc(층 1·2 다시).
# python t162d_g3s.py gen <seed> <secs> -> t162d_l3_<seed>.json · crit|rc <json> [i]   env: DBG A3S NB AM NTRI NX GA SVB CAP
import sys, os, json, math, copy, time, numpy as np
from t162d_g3 import *
import t162d_g3 as B
PM = tuple(L1['planets'][0]['p']); SHIP = tuple(L1['ship']); RP = tuple(REFL['p']); FINP = [tuple(ENT[0]), GF] + [tuple(e['p']) for _, e in FIN['els']]
FPATH = [tuple(p) for p in json.load(open(os.path.join(DIR, 't162d_fpath.json')))]  # 피날레 기본 궤적(8f마다) — 거성·요정 중력이 닿지 않게
def fpd(p): return min(dist(p, q_) for q_ in FPATH + FINP)
def inb(p, m=60, x0=0, x1=W): return x0 + m < p[0] < x1 - m and m < p[1] < H - m
def cell(p): return int(p[0]//40), int(p[1]//40)
def free(Mk, p): a, b = cell(p); return 0 <= a < Mk.shape[0] and 0 <= b < Mk.shape[1] and not Mk[a, b]
def dens(X, Y, c=40):
    Mk = np.zeros((W//c + 1, H//c + 1), bool); ok = np.isfinite(X) & (X > 0) & (X < W) & (Y > 0) & (Y < H)
    Mk[(X[ok]//c).astype(int), (Y[ok]//c).astype(int)] = True; return Mk
def dil(Mk, d=1):
    o = Mk.copy()
    for dx in range(-d, d + 1):
        for dy in range(-d, d + 1): o |= np.roll(np.roll(Mk, dx, 0), dy, 1)
    return o
def mask12():  # 층 1·2 이긴 길이 가는 40px 칸
    l = dict(A3=0, fu3=.6); w1 = np.nonzero(rc1(l))[0]; q1 = runX(lay3(l, 1), [w1, 0*w1, 0*w1], 600, trace=True)
    Ls = np.arange(0, PER, 8); g2 = rc2(l, Ls, 8, 4, 30); AN = ANg(int(round(SRC['l2']['fu2']*60)), 8, 4, 30); ij = np.argwhere(g2)
    q2 = runX(lay3(l, 2), [Ls[ij[:, 0]], V_([AN[j][0] for j in ij[:, 1]]), V_([AN[j][1] for j in ij[:, 1]])], 600, trace=True)
    return dens(q1['X'], q1['Y']) | dens(q2['X'], q2['Y'])
def near(X, Y, P, rr):
    d = np.nan_to_num(np.hypot(X - P[0], Y - P[1]), nan=1e9); ok = d.min(0) < rr; return ok, np.where(ok, np.argmax(d < rr, 0), 10**6)
def worm(Ein, A, Bx, Cc, ph): return [dict(p=rd(Ein), partner=1, alt=2, alt2=3, hyper=True, ph=int(ph), off=(0., 0.), off_b=(0., 0.), off_c=(0., 0.)),
                                     dict(p=rd(A), partner=-1, exit=True, hyper=True), dict(p=rd(Bx), partner=-1, exit=True, hyper=True), dict(p=rd(Cc), partner=-1, exit=True, hyper=True)]
def grid3(l, Ls, sA=10, nA=24, sN=4, mf=1600, **kw):  # L x (A,N)(첫 칸 = 방치) -> Goal bool
    t = int(round(l['fu3']*60)); AN = [(0, 0)] + [(a, n) for a in range(0, nA*sA, sA) for n in range(3, t + 1, sN)]
    LL = np.repeat(Ls, len(AN)); AA = np.tile([a for a, n in AN], len(Ls)); NN = np.tile([n for a, n in AN], len(Ls))
    q = runX(lay3(l, 3, **kw), [LL, AA, NN], mf); return (q['res'] == 1).reshape(len(Ls), len(AN)), AN
def st3(r, Mk):
    A3 = float(r.choice([float(x) for x in E('A3S', '14,16,18,20').split(',')])); fu3 = round(float(r.uniform(.4, .8)), 2); t = int(round(fu3*60)); DBG = E('DBG')
    l = dict(A3=A3, fu3=fu3, L3={}); n = int(E('NB', 3000)); AM = int(E('AM', 240))
    X = [r.integers(0, 360, n), r.integers(0, AM, n), r.integers(3, t + 1, n)]; q = runX(lay3(l), X, 700, trace=True); hit, kR = near(q['X'], q['Y'], RP, 40); hi = np.nonzero(hit)[0]
    if len(hi) < 200: return no('b0')
    Xh = [x[hi] for x in X]; kh = kR[hi]
    for _ in range(int(E('NTRI', 6))):
        i = int(r.integers(len(hi))); col = q['X'][:, hi[i]]; e = int(np.sum(np.isfinite(col))) - 2
        kk = [k for k in range(kh[i] + 8, min(e, kh[i] + 120)) if inb((q['X'][k, hi[i]], q['Y'][k, hi[i]]), 100, 0, 1650)]
        if not kk: no('w0'); continue
        k2 = int(r.choice(kk)); cc = V_([q['X'][k2, hi[i]], q['Y'][k2, hi[i]]]); hb = math.degrees(math.atan2(q['Y'][k2, hi[i]] - q['Y'][k2 - 2, hi[i]], q['X'][k2, hi[i]] - q['X'][k2 - 2, hi[i]]))
        away = math.degrees(math.atan2(cc[1] - C[1], cc[0] - C[0])); sg = 1 if ((away - hb + 540) % 360 - 180) > 0 else -1
        sz = [float(round(r.uniform(200, 300))), float(round(r.uniform(80, 110)))]; ang = round((hb + sg*r.uniform(*[float(x) for x in E('TANG', '25,100').split(',')]) + 180) % 360 - 180, 1)
        cen = cc + V_([math.cos(math.radians(ang)), math.sin(math.radians(ang))])*sz[0]*.4
        if dist(cen, RP) < sz[0]/2 + 60 or dist(cen, C) < 380 or dist(cen, SHIP) < 160 or dist(cen, PM) < 160 or not inb(cen, 90, 0, 1650): no('w1'); continue
        l2 = dict(l, EB=dict(wind=[dict(p=rd(cen), size=sz, ang=ang, hyper=True, bend=float(round(r.uniform(300, 600))))]))
        qb = runX(lay3(l2), Xh, 900, trace=True); Xb, Yb = qb['X'], qb['Y']; svb = np.isfinite(Xb[np.minimum(kh + 220, 899), np.arange(len(hi))])
        if DBG: print('svb', round(float(svb.mean()), 2), flush=True)
        if svb.mean() < float(E('SVB', .25)): no('w2'); continue
        qn = runX(lay3(l), Xh, 900, trace=True); Xn, Yn = qn['X'], qn['Y']  # ▲ 없는 다발(입구를 여기 두지 않음 — ▲ 없이 0)
        sv = np.nonzero(svb)[0]; c10 = 10; H10 = np.zeros((W//c10 + 1, H//c10 + 1), int)
        for jj in sv:
            f0 = int(kh[jj]) + 20; xs, ys = Xb[f0:f0 + 300, jj], Yb[f0:f0 + 300, jj]; ok = np.isfinite(xs) & (xs > 0) & (xs < W) & (ys > 0) & (ys < H)
            for a, b in set(zip((xs[ok]//c10).astype(int).tolist(), (ys[ok]//c10).astype(int).tolist())): H10[max(0, a-1):a+2, max(0, b-1):b+2] += 1
        Hn = np.zeros_like(H10)
        for jj in range(len(hi)):
            f0 = int(kh[jj]) + 10; xs, ys = Xn[f0:f0 + 400, jj], Yn[f0:f0 + 400, jj]; ok = np.isfinite(xs) & (xs > 0) & (xs < W) & (ys > 0) & (ys < H)
            for a, b in set(zip((xs[ok]//c10).astype(int).tolist(), (ys[ok]//c10).astype(int).tolist())): Hn[max(0, a-3):a+4, max(0, b-3):b+4] += 1
        Ein = None; Hs = np.where(Hn <= float(E('NOT', .005))*len(hi), H10, 0)
        for o in np.argsort(-Hs.ravel())[:300]:
            E_ = V_([(o // H10.shape[1] + .5)*c10, (o % H10.shape[1] + .5)*c10])
            if not inb(E_, 90, 0, 1650) or not free(Mk, E_) or dist(E_, C) < 450 or dist(E_, PM) < 160 or dist(E_, RP) < 150 or dist(E_, SHIP) < 250 or dist(E_, cen) < 60: no('e0'); continue
            if near(Xn, Yn, E_, 34)[0].mean() > float(E('NOT', .002)): no('e3'); continue
            cap, kE = near(Xb, Yb, E_, 22)
            if cap[svb].mean() < float(E('CAP', .2)): no('e1'); continue
            Ein = E_; break
        if Ein is None: continue
        ic = np.nonzero(cap)[0]; Xc = [x[ic] for x in Xh]
        if DBG: print('Ein', rd(Ein), 'cap', len(ic), flush=True)
        kE_ = np.minimum(kE[ic], 897); jj_ = np.arange(len(ic)); ci = ic
        vx = Xb[kE_ + 1, ci] - Xb[kE_ - 1, ci]; vy = Yb[kE_ + 1, ci] - Yb[kE_ - 1, ci]; ok_ = np.isfinite(vx) & np.isfinite(vy)
        if ok_.sum() < 20: no('e2'); continue
        hin = math.atan2(np.median(np.sin(np.arctan2(vy[ok_], vx[ok_]))), np.median(np.cos(np.arctan2(vy[ok_], vx[ok_])))); sin_ = float(np.median(np.hypot(vx[ok_], vy[ok_])))*30
        fa = A3 + float(np.median(X[0][hi][ic] + kE[ic]))/60
        if DBG: print(' arrive heading', round(math.degrees(hin)), 'speed', round(sin_), 'age', round(fa, 1), flush=True)
        for _ in range(int(E('NX', 40))):
            sp = V_([r.uniform(950, 1700), r.uniform(130, 870)])
            if not inb(sp, 130, 0, 1700) or min(dist(sp, p_) for p_ in FINP) < float(E('GFD', 400)) or dist(sp, Ein) < 200 or dist(sp, PM) < 350 or dist(sp, RP) < 300 or dist(sp, SHIP) < 400 or not free(Mk, sp): no('x0'); continue
            gi = dict(p=rd(sp), strong=True, hyper=True, phase=round(float(r.uniform(0, 4)), 2)); A_ = None
            for s0 in r.permutation([sin_ + d_ for d_ in (-90, -60, -30, 0, 30, 60, 90)]):  # 피날레 진입에서 거꾸로(속도 뒤집어) 날려 들어오는 방향·속력이 맞는 자리
                th = float(ENT[1]); rv = dict(ship=tuple(ENT[0]), v0=(-s0*math.cos(th), -s0*math.sin(th)), wb=(0, 0, W, H), margin=140., vmax=388., fuel=1e-6,
                                              collapse=dict(L1['collapse'], age0=fa), sun=[gi], planets=copy.deepcopy(L1['planets']))
                qr = M.run(rv, [10**7], [10**7], L=0, maxf=500, trace=True); T = V_([(a[0][0], a[1][0], a[2][0], a[3][0]) for a in qr['tr']])
                e_ = int(qr['fr'][0]) if qr['res'][0] > 0 else len(T)
                for k in range(30, min(e_, len(T)) - 2):
                    hf = math.atan2(-T[k, 3], -T[k, 2]); sk = math.hypot(T[k, 2], T[k, 3])
                    if abs((hf - hin + math.pi) % (2*math.pi) - math.pi) < math.radians(float(E('HT', 3))) and abs(sk - sin_) < 30 and inb(T[k, :2], 80, 0, 1740) and free(Mk, T[k, :2]) and dist(T[k, :2], Ein) > 250 and dist(T[k, :2], C) > 700:
                        A_ = V_(T[k, :2]); break
                if A_ is not None: break
            if A_ is None: no('xr'); continue
            la = dict(l2, L3=dict(worm=worm(Ein, A_, A_, A_, 0), sun=[gi]))
            qa = runX(lay3(la), Xc, 1600); gA = qa['res'] == 1
            if DBG and gA.sum(): print(' exitA', rd(A_), 'giant', rd(sp), 'goal', int(gA.sum()), 'of', len(ic), flush=True)
            gnw = runX(lay3(la, worm=False), Xc, 1600)['res'] == 1; gA = gA & ~gnw  # 웜홀 없이 이기는 길(우회로)은 빼고 셈
            if gA.sum() < int(E('GA', 8)) or gnw.sum() > .2*gA.sum(): no('x1'); continue
            g0 = runX(lay3(dict(la, L3=dict(worm=la['L3']['worm']))), Xc, 1600)['res'] == 1  # 거성 없이
            if (g0 ^ gA).sum() < .3*gA.sum(): no('xg'); continue
            okBC = None
            for _ in range(60):  # 출구 B(블랙홀 곁) · 검은 요정 + 출구 C(부채꼴)
                ab = r.uniform(0, 2*math.pi); B_ = V_(C) + V_([math.cos(ab), math.sin(ab)])*r.uniform(170, 300)
                fp = V_([r.uniform(900, 1700), r.uniform(90, 930)]); ac = r.uniform(0, 2*math.pi); C_ = fp + V_([math.cos(ac), math.sin(ac)])*r.uniform(70, 130)
                if not inb(B_, 60) or not inb(C_, 60) or not free(Mk, fp) or not free(Mk, C_) or min(dist(fp, p_) for p_ in FINP) < 380 or dist(fp, sp) < 260 or dist(fp, A_) < 220 or dist(fp, Ein) < 200 or dist(fp, C) < 650 or dist(fp, PM) < 250 or dist(fp, RP) < 250: no('c0'); continue
                fy = dict(p=rd(fp), cls=1, ab='sprite', fan=90, spin=float(r.choice([-1, 1])), strong=True, hyper=True)
                lb = dict(la, L3=dict(la['L3'], worm=worm(Ein, B_, B_, B_, 0), planets=[fy])); rb = runX(lay3(lb), Xc, 1600)['res']
                lc = dict(la, L3=dict(la['L3'], worm=worm(Ein, C_, C_, C_, 0), planets=[fy])); rcc = runX(lay3(lc), Xc, 1600)['res']
                if DBG: print('  B', np.unique(rb[gA], return_counts=True), 'C', np.unique(rcc[gA], return_counts=True), flush=True)
                if (rb[gA] == 1).any() or (rcc[gA] == 1).any() or (rb[gA] == 5).mean() < .7 or (rcc[gA] == 8).mean() < .5: no('c1'); continue
                okBC = (B_, C_, fy); break
            if okBC is None: continue
            B_, C_, fy = okBC; lw = dict(la, L3=dict(la['L3'], planets=[fy])); best = None
            for ph in range(0, 240, 20):
                lw['L3']['worm'] = worm(Ein, A_, B_, C_, ph); Gw, AN = grid3(lw, np.arange(0, PER, 8)); w = float(Gw[:, 1:].any(1).mean())
                if DBG: print('  ph', ph, 'w3', round(w, 3), 'idle', int(Gw[:, 0].sum()), flush=True)
                if Gw[:, 0].any(): continue
                if best is None or wd(w) < best[0]: best = (wd(w), ph, w)
                if wd(w) == 0: break
            if best is None or best[0] > .03: no('x9'); continue
            lw['L3']['worm'] = worm(Ein, A_, B_, C_, best[1]); return copy.deepcopy(lw), best[2]
    return None
def crit3(l):  # 고운 L(1f, 거친 A·N) 창·띠 · ▲ 없이 · 웜홀 없이 · 방치
    Ls = np.arange(PER); Gw, AN = grid3(l, Ls); wf = Gw[:, 1:].any(1); idle = int(Gw[:, 0].sum())
    Lc = np.arange(0, PER, 4); n_t = int(grid3(l, Lc, tri=False)[0].sum()); n_w = int(grid3(l, Lc, worm=False)[0].sum())
    return dict(w3=round(window(wf), 3), b3=bands(wf)[:3], L0=int(np.nonzero(wf)[0][0]) if wf.any() else -1, idle=idle, noTri=n_t, noWorm=n_w, n=int(Gw[::4].sum()))
def recheck(l):
    w1 = rc1(l); g2 = rc2(l, np.arange(0, PER, 2)); w2 = g2.any(1)
    return dict(w1=round(window(w1), 3), b1=bands(w1)[:3], w2=round(window(w2), 3), b2=bands(w2)[:3])
def J(o): return json.loads(json.dumps(o, default=lambda x: x.tolist() if hasattr(x, 'tolist') else float(x)))
if __name__ == '__main__' and sys.argv[1] == 'gen':
    seed, secs = int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); out = []
    MKF = os.path.join(DIR, '_t162d_mk.npy')
    if os.path.exists(MKF): Mk = np.load(MKF)
    else: Mk = dil(mask12(), 1); np.save(MKF, Mk)
    print('mask', int(Mk.sum()), 'of', Mk.size, round(time.time() - t0, 1), flush=True)
    while time.time() - t0 < secs:
        res = st3(r, Mk)
        if not res: continue
        lw, w = res; out.append(J(lw)); print('cand', len(out), 'w3c', round(w, 3), {k: lw[k] for k in ('A3', 'fu3')}, J(lw['EB']), J(lw['L3']), flush=True)
        json.dump(out, open(os.path.join(DIR, f't162d_l3_{seed}.json'), 'w'), indent=0)
    print('FAIL', dict(sorted(B.FAIL.items(), key=lambda x: -x[1])), flush=True)
if __name__ == '__main__' and sys.argv[1] in ('crit', 'rc'):
    Ls_ = json.load(open(sys.argv[2])); idx = [int(sys.argv[3])] if len(sys.argv) > 3 else range(len(Ls_))
    for i in idx: print(i, sys.argv[1], (crit3 if sys.argv[1] == 'crit' else recheck)(Ls_[i]), flush=True)
if __name__ == '__main__' and sys.argv[1] == 'critp':  # 나눠 재기(한 명령 5분 안): part 0·1 = 고운 L 반씩, 2 = ▲ 없이·웜홀 없이(L 4f)
    l = json.load(open(sys.argv[2]))[int(sys.argv[3])]; pt = int(sys.argv[4]); fn = os.path.join(DIR, f'_t162d_crit_{os.path.basename(sys.argv[2])}_{sys.argv[3]}_{pt}.npy')
    if pt < 2: Gw, AN = grid3(l, np.arange(pt*360, pt*360 + 360), 6, 40, 3); np.save(fn, Gw); print('saved', fn, Gw.shape)
    else:
        Lc = np.arange(0, PER, 4); a = grid3(l, Lc, tri=False)[0]; b = grid3(l, Lc, worm=False)[0]; np.save(fn, np.stack([a, b])); print('noTri', int(a.sum()), 'noWorm', int(b.sum()), 'L', np.nonzero(a.any(1))[0][:5]*4, np.nonzero(b.any(1))[0][:5]*4)
if __name__ == '__main__' and sys.argv[1] == 'critsum':
    n, i = os.path.basename(sys.argv[2]), sys.argv[3]; G = np.vstack([np.load(os.path.join(DIR, f'_t162d_crit_{n}_{i}_{p}.npy')) for p in (0, 1)]); wf = G[:, 1:].any(1)
    print('w3', round(window(wf), 3), 'bands', bands(wf)[:4], 'L0', int(np.nonzero(wf)[0][0]) if wf.any() else -1, 'idle', int(G[:, 0].sum()), 'cells', int(G[:, 1:].sum()), 'winL', [(int(a), int(b)) for a, b in zip(*np.nonzero(np.diff(np.r_[0, wf.astype(int), 0]) != 0)[0].reshape(-1, 2).T)][:8])
