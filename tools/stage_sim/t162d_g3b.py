# T162d Stage 150 층 3 탐색 판 b(둘째 바퀴 뒤쪽). 판 a(t162d_g3s.py: 출구 A 뒤 조석 거성 스윙바이로 진입)는 해법 띠 2f(바늘)라 버림.
#  판 b: 출구 A = 피날레 진입 (1770, 369) 0.61 rad 줄 위 XD px 앞 — 워프가 자리를 딱 맞춰 주므로 입구 도착 방향만 ±6°면 됨.
#  조석 거성은 입구 앞(코로나·중력이 입구로 가는 길을 고름) · ▲ 강착류 띠 = 방향 깔때기(띠 각 35° ±30) · 입구 = ▲ 뒤 "방향 0.61 ±5°·속력 > 215"
#  프레임이 가장 많이 지나는 10px 칸(▲ 없는 다발이 가는 칸·층 1·2 이긴 길 칸 밖) -> 출구 B·검은 요정·출구 C -> 박자 ph.
# python t162d_g3b.py genb <seed> <secs> -> t162d_l3b_<seed>.json   env: DBG A3S NB AM NTRI XD HG GA NOT
import sys, os, json, math, copy, time, numpy as np
from t162d_g3s import *
import t162d_g3 as B
def st3b(r, Mk):
    A3 = float(r.choice([float(x) for x in E('A3S', '18,20,22,24').split(',')])); fu3 = round(float(r.uniform(.4, .8)), 2); t = int(round(fu3*60)); DBG = E('DBG')
    th = float(ENT[1]); D = float(E('XD', 90)); A_ = V_(ENT[0]) - D*V_([math.cos(th), math.sin(th)])
    SAFE = [tuple(map(float, k.split(','))) for k, v in json.load(open(os.path.join(DIR, '_t162d_gsafe.json'))).items() if HLO <= v[0] <= HHI and v[1] and v[1][0] >= 6]  # 층 1을 안 깨는 거성 자리(_t162d_gsafe.py)
    sp = V_(SAFE[int(r.integers(len(SAFE)))]) + r.uniform(-15, 15, 2)
    if fpd(sp) < float(E('GFD', 540)) or dist(sp, PM) < 330 or dist(sp, RP) < 300 or dist(sp, SHIP) < 400 or dist(sp, C) < 600 or dist(sp, A_) < 250 or not free(Mk, sp): return no('g0')
    gi = dict(p=rd(sp), strong=True, hyper=True, phase=round(float(r.uniform(0, 4)), 2))
    l = dict(A3=A3, fu3=fu3, L3=dict(sun=[gi])); n = int(E('NB', 3000)); AM = int(E('AM', 240))
    w1 = rc1(l); b1 = bands(w1)
    if not (HLO <= window(w1) <= HHI and b1 and b1[0] >= 6): return no('g1')  # 거성이 층 1 길을 바꾸지 않게(둘째 바퀴: (1045,149) 거성이 층 1 창 17.5 -> 23.6%)
    X = [r.integers(0, 360, n), r.integers(0, AM, n), r.integers(3, t + 1, n)]; q = runX(lay3(l), X, 700, trace=True); hit, kR = near(q['X'], q['Y'], RP, 40); hi = np.nonzero(hit)[0]
    if len(hi) < 200: return no('b0')
    Xh = [x[hi] for x in X]; kh = kR[hi]; qn = runX(lay3(l), Xh, 900, trace=True); Xn, Yn = qn['X'], qn['Y']
    for _ in range(int(E('NTRI', 8))):
        i = int(r.integers(len(hi))); e = int(np.sum(np.isfinite(Xn[:, i]))) - 2
        kk = [k for k in range(kh[i] + 8, min(e, kh[i] + 160)) if inb((Xn[k, i], Yn[k, i]), 100, 0, 1600)]
        if not kk: no('w0'); continue
        k2 = int(r.choice(kk)); cc = V_([Xn[k2, i], Yn[k2, i]]); ang = round(math.degrees(th) + r.uniform(-30, 30), 1)
        sz = [float(round(r.uniform(220, 320))), float(round(r.uniform(80, 110)))]; cen = cc + V_([math.cos(math.radians(ang)), math.sin(math.radians(ang))])*sz[0]*.4
        if dist(cen, RP) < sz[0]/2 + 60 or dist(cen, C) < 380 or dist(cen, SHIP) < 160 or dist(cen, PM) < 160 or dist(cen, sp) < 112 + sz[0]/2 + 40 or not inb(cen, 90, 0, 1600): no('w1'); continue
        l2 = dict(copy.deepcopy(l), EB=dict(wind=[dict(p=rd(cen), size=sz, ang=ang, hyper=True, bend=float(round(r.uniform(300, 700))))]))
        qb = runX(lay3(l2), Xh, 900, trace=True); Xb, Yb = qb['X'], qb['Y']
        c10 = 10; Hg = np.zeros((W//c10 + 1, H//c10 + 1)); Hn = np.zeros_like(Hg)
        for jj in range(len(hi)):
            f0 = int(kh[jj]) + 10
            for XX, YY, HH, dd, tol in ((Xb, Yb, Hg, 0, 5), (Xn, Yn, Hn, 2, 8)):
                xs, ys = XX[f0:f0 + 500, jj], YY[f0:f0 + 500, jj]; ok = np.isfinite(xs) & (xs > 0) & (xs < W) & (ys > 0) & (ys < H)
                if len(xs) > 2:  # 방향 0.61 ±tol° · 속력 > 215 인 프레임만(▲ 없는 다발은 ±8° — 이길 수 있는 프레임만 막음)
                    vx = np.gradient(xs); vy = np.gradient(ys); hh = np.arctan2(vy, vx); ss = np.hypot(vx, vy)*60
                    ok &= (np.abs((hh - th + np.pi) % (2*np.pi) - np.pi) < math.radians(tol)) & (ss > 215)
                for a, b in set(zip((xs[ok]//c10).astype(int).tolist(), (ys[ok]//c10).astype(int).tolist())): HH[max(0, a-dd):a+dd+1, max(0, b-dd):b+dd+1] += 1
        Hs = np.where(Hn <= float(E('NOT', .005))*len(hi), Hg, 0); Ein = None
        if DBG: print(' tri', ang, 'Hg', int(Hg.max()), 'Hs', int(Hs.max()), 'n', len(hi), flush=True)
        for o in np.argsort(-Hs.ravel())[:200]:
            if Hs.ravel()[o] < int(E('HG', 15)): break
            E_ = V_([(o // Hs.shape[1] + .5)*c10, (o % Hs.shape[1] + .5)*c10])
            if not inb(E_, 90, 0, 1600) or not free(Mk, E_) or dist(E_, C) < 450 or dist(E_, PM) < 160 or dist(E_, RP) < 150 or dist(E_, SHIP) < 250 or dist(E_, sp) < 200 or dist(E_, A_) < 250: no('e0'); continue
            Ein = E_; break
        if Ein is None: no('e1'); continue
        cap, kE = near(Xb, Yb, Ein, 22); ic = np.nonzero(cap)[0]; Xc = [x[ic] for x in Xh]
        la = dict(l2, L3=dict(l2['L3'], worm=worm(Ein, A_, A_, A_, 0))); gA = runX(lay3(la), Xc, 1600)['res'] == 1
        gnw = runX(lay3(la, worm=False), Xc, 1600)['res'] == 1; gA &= ~gnw
        if DBG: print(' Ein', rd(Ein), 'score', int(Hs.max()), 'cap', len(ic), 'goal', int(gA.sum()), 'noworm', int(gnw.sum()), flush=True)
        if E('DUMP') and Hs.max() > 100: json.dump(dict(la=J(la), X=J(Xc)), open('_t162d_dump.json', 'w')); sys.exit()
        if gA.sum() < int(E('GA', 15)) or gnw.sum() > .2*gA.sum(): no('x1'); continue
        g0 = runX(lay3(dict(la, L3=dict(worm=la['L3']['worm']))), Xh, 1600)['res'] == 1; g1 = runX(lay3(la), Xh, 1600)['res'] == 1
        if (g0 ^ g1).sum() < .3*max(1, g1.sum()): no('xg'); continue  # 거성 관여
        okBC = None
        for _ in range(60):
            ab = r.uniform(0, 2*math.pi); B_ = V_(C) + V_([math.cos(ab), math.sin(ab)])*r.uniform(170, 300)
            fp = V_([r.uniform(900, 1700), r.uniform(90, 930)]); ac = r.uniform(0, 2*math.pi); C_ = fp + V_([math.cos(ac), math.sin(ac)])*r.uniform(70, 130)
            if not inb(B_, 60) or not inb(C_, 60) or not free(Mk, fp) or not free(Mk, C_) or fpd(fp) < 300 or dist(fp, sp) < 260 or dist(fp, A_) < 220 or dist(fp, Ein) < 200 or dist(fp, C) < 650 or dist(fp, PM) < 250 or dist(fp, RP) < 250 or dist(fp, cen) < 200: no('c0'); continue
            fy = dict(p=rd(fp), cls=1, ab='sprite', fan=90, spin=float(r.choice([-1, 1])), strong=True, hyper=True)
            rb = runX(lay3(dict(la, L3=dict(la['L3'], worm=worm(Ein, B_, B_, B_, 0), planets=[fy]))), Xc, 1600)['res']
            rcc = runX(lay3(dict(la, L3=dict(la['L3'], worm=worm(Ein, C_, C_, C_, 0), planets=[fy]))), Xc, 1600)['res']
            if (rb[gA] == 1).any() or (rcc[gA] == 1).any() or (rb[gA] == 5).mean() < .7 or (rcc[gA] == 8).mean() < .5: no('c1'); continue
            okBC = (B_, C_, fy); break
        if okBC is None: continue
        B_, C_, fy = okBC; lw = dict(la, L3=dict(la['L3'], planets=[fy])); best = None
        for fu in (fu3, round(fu3 - .1, 2), round(fu3 - .2, 2)):
            if fu < .3: break
            lw['fu3'] = fu; got = False
            for ph in range(0, 240, 30):
                lw['L3']['worm'] = worm(Ein, A_, B_, C_, ph); Gw, AN = grid3(lw, np.arange(0, PER, 8)); w = float(Gw[:, 1:].any(1).mean())
                if DBG: print('  fu', fu, 'ph', ph, 'w3', round(w, 3), 'idle', int(Gw[:, 0].sum()), flush=True)
                if w < HLO - .05: got = True
                if Gw[:, 0].any(): continue
                if best is None or wd(w) < best[0]: best = (wd(w), ph, w, fu)
                if wd(w) == 0: break
            if (best and best[0] == 0) or got: break
        if best is None or best[0] > .03: no('x9'); continue
        lw['fu3'] = best[3]; lw['L3']['worm'] = worm(Ein, A_, B_, C_, best[1]); w1 = rc1(lw); b1 = bands(w1)
        if not (HLO <= window(w1) <= HHI and b1 and b1[0] >= 6): no('r1'); continue
        if grid3(lw, np.arange(0, PER, 8), tri=False)[0].sum() > 2: no('rt'); continue  # ▲ 없이 0(거친)
        return copy.deepcopy(lw), best[2]
    return None
if __name__ == '__main__' and sys.argv[1] == 'genb':
    seed, secs = int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); out = []; Mk = np.load(os.path.join(DIR, '_t162d_mk.npy'))
    while time.time() - t0 < secs:
        res = st3b(r, Mk)
        if not res: continue
        lw, w = res; out.append(J(lw)); print('cand', len(out), 'w3c', round(w, 3), {k: lw[k] for k in ('A3', 'fu3')}, flush=True)
        json.dump(out, open(os.path.join(DIR, f't162d_l3b_{seed}.json'), 'w'), indent=0)
    print('FAIL', dict(sorted(B.FAIL.items(), key=lambda x: -x[1])), flush=True)
