# T116b Stage 67 배치 생성(sim29): 행성 M 영향권 안 출발 → 밀기 1(A1, N1)이 휘는 길 → 화염 행성 곁에서 급유 캡슐 길이 그 길을 가로지름
#  → 레이저 빔이 뒤 길을 가로지름 → Goal 칸. 급유선·레이저 주기 300(같은 박자).
#  1차 표 = L(0~299, STEPL) × A1 × N1 (2차 없음). 궤적의 연료가 는 프레임 = 급유 프레임 cf.
#  2차 표 = 급유한 원소마다 A2 = cf + 1, N2(2..N2MAX). Goal 칸 조건: 1차 궤적(2차 없음)이 안 닿음(캡슐·2차 없이 WIN 0),
#  출발 창 60~WLMAX. 정밀 단계(Goal 반경 26+REACH): 레이저 무효·화염 무효·급유선 없음 각각 다시 재서 적는다.
#  사용: python t116bg.py <seed> <초>   → 줄마다 [EXACT ...] + 배치 json
import os, sys, json, time, numpy as np
import sim29 as S
from t111g import with_item, circ, bands, seg_clear
C = 24; NX, NY = 48, 27; R = 44.0; k = int(np.ceil(R/C))
DISK = [(dy, dx) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if np.hypot(dx, dy)*C <= R]
PER = 300
STEPL = int(os.environ.get('STEPL', 10)); Ls = np.arange(0, PER, STEPL)
AST = int(os.environ.get('AST', 4)); AMAX = int(os.environ.get('AMAX', 96)); As = np.arange(0, AMAX + 1, AST)
NST = int(os.environ.get('NST', 5)); N2ST = int(os.environ.get('N2ST', 2))
WLMAX = int(os.environ.get('WLMAX', 240)); MAXF = int(os.environ.get('MAXF', 900))
GAIN = int(os.environ.get('GAIN', 30)); FIRE = float(os.environ.get('FIRE', 0.2))
GR = 26 + S.REACH
FSTART = float(os.environ.get('FSTART', 0.5))


def at_L(lay, L):
    sh = lambda ph, per: ((round(ph*60) + L) % per)/60.0
    return dict(lay, turret=[dict(t, phase=sh(t['phase'], t['period'])) for t in lay.get('turret', [])])


def no_tanker(lay):
    return dict(lay, turret=[t for t in lay['turret'] if t['kind'] != 'tanker'])


def laser_off(lay):
    return dict(lay, turret=[dict(t, item='ability_off') if t['kind'] == 'laser' else t for t in lay['turret']])


def fire_off(lay):
    return dict(lay, planets=[dict(p, item='ability_off') if p.get('ab') == 'fire' else p for p in lay['planets']])


def grid1(nf):
    Ns = np.unique(np.r_[np.arange(0, nf + 1, NST), nf])
    AA, NN = np.meshgrid(As, Ns, indexing='ij'); return AA.ravel(), NN.ravel()


def trace_xy(o):
    if not len(o["tr"]): return None, None, None, None
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); Fu = np.array([t[4] for t in o['tr']])
    dead = o['fr']; al = np.arange(len(X))[:, None] < np.where(dead > 0, dead - 1, 10**6)[None, :]
    return X, Y, al, Fu


def two_pass(lay, L, AA, NN, n2max):
    """L 하나: 1차(A1,N1) 궤적 + 급유한 원소의 2차(N2) 궤적. 반환 (X1,Y1,al1), (X2,Y2,al2, idx, N2s)"""
    lL = at_L(dict(lay, G=None, star=None), int(L))
    o1 = S.run(lL, AA, AA + NN, L=0, maxf=MAXF, trace=True)
    X1, Y1, al1, Fu = trace_xy(o1)
    inc = np.diff(Fu, axis=0) > 1e-9
    has = inc.any(0); cf = np.where(has, inc.argmax(0) + 1, -1)  # 연료가 는 프레임(그 프레임 값이 커짐)
    idx = np.where(has)[0]
    N2s = np.arange(N2ST, n2max + 1, N2ST)
    if len(idx) == 0: return (X1, Y1, al1), None
    I = np.repeat(idx, len(N2s)); NN2 = np.tile(N2s, len(idx)); A2 = cf[I] + 1
    o2 = S.run(lL, AA[I], AA[I] + NN[I], L=0, A2=A2, B2=A2 + NN2, maxf=MAXF, trace=True)
    X2, Y2, al2, _ = trace_xy(o2)
    return (X1, Y1, al1), (X2, Y2, al2, I, NN2, o2, NN[I])


def cells(X, Y, al):
    n = X.shape[1]; V = np.zeros((n, NY, NX), bool)
    for f in range(X.shape[0]):
        ins = al[f] & (X[f] >= 0) & (X[f] < NX*C) & (Y[f] >= 0) & (Y[f] < NY*C); i = np.where(ins)[0]
        V[i, (Y[f, i]//C).astype(int), (X[f, i]//C).astype(int)] = True
    D = np.zeros_like(V)
    for dy, dx in DISK: D |= np.roll(np.roll(V, dy, 1), dx, 2)
    return D.reshape(n, -1)


DBG = dict(n=0, cap=0, c=0, w=0, o=0)


def exact(lay, goals, nf, n2max, **kw):
    """goal마다 L별 WIN 수(2차 궤적이 Goal 반경 안) · 1차로 닿는 수 · 2차 WIN 중 N2 최대도 WIN 비율"""
    AA, NN = grid1(nf); W2 = np.zeros((len(goals), len(Ls))); W1 = np.zeros((len(goals), len(Ls))); HL = np.zeros(len(goals))
    SP = [[] for _ in goals]
    for i, L in enumerate(Ls):
        p1, p2 = two_pass(lay, L, AA, NN, n2max)
        X1, Y1, al1 = p1
        for g, (gx, gy) in enumerate(goals):
            W1[g, i] = (al1 & (np.hypot(X1 - gx, Y1 - gy) < GR)).any(0).sum()
        if p2 is None or p2[0] is None: continue
        X2, Y2, al2, I, NN2, o2, N1x = p2; over = N1x + NN2 > nf
        for g, (gx, gy) in enumerate(goals):
            h0 = (al2 & (np.hypot(X2 - gx, Y2 - gy) < GR)).any(0); W1[g, i] += (h0 & ~over).sum(); h = h0 & over
            W2[g, i] = h.sum(); HL[g] += (h & (NN2 == NN2.max())).sum()
            if h.any() and len(SP[g]) < 8:
                e = int(np.where(h)[0][len(np.where(h)[0])//2]); hit = int(np.argmax(al2[:, e] & (np.hypot(X2[:, e] - gx, Y2[:, e] - gy) < GR)))
                SP[g].append(np.c_[X2[:hit, e], Y2[:hit, e]])
    exact.SP = SP
    return W2, W1, HL


N1ST = int(os.environ.get('N1ST', 3)); NFS = np.arange(int(os.environ.get('NF0', 30)), int(os.environ.get('NF1', 66)) + 1, 3)


def score(lay):
    for L in Ls[::3]:
        o = S.run(at_L(lay, int(L)), [0], [0], L=0, maxf=MAXF)
        if int(o['res'][0]) in (0, 1): return []
    DBG['idle'] = DBG.get('idle', 0) + 1
    big = dict(lay, fuel=4.0)
    N1s = np.arange(0, NFS.max() + 1, N1ST); AA, NN = np.meshgrid(As, N1s, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    caps = np.round(NFS*S.CAP_RATIO).astype(int); n2max = int(caps.max()) + NFS.max()//2
    VAL = np.zeros((len(NFS), len(Ls), NX*NY), bool); INV = np.zeros((len(NFS), NX*NY), bool); ncap = 0
    for i, L in enumerate(Ls):
        p1, p2 = two_pass(big, L, AA, NN, n2max)
        D1 = cells(*p1)
        for j, nf in enumerate(NFS): INV[j] |= D1[NN <= nf].any(0)
        if p2 is None: continue
        ncap += 1
        D2 = cells(p2[0], p2[1], p2[2]); N1x = p2[6]; N2x = p2[4]
        for j, nf in enumerate(NFS):
            ok1 = N1x <= nf
            INV[j] |= D2[ok1 & (N1x + N2x <= nf)].any(0)
            VAL[j, i] = D2[ok1 & (N1x + N2x > nf) & (N2x <= nf - N1x + caps[j])].any(0)
    if ncap == 0: return []
    DBG['cap'] += 1
    best = []
    for j, nf in enumerate(NFS):
        cand = VAL[j].any(0) & ~INV[j]
        for c in np.where(cand)[0]:
            wl = circ(VAL[j, :, c])*STEPL
            if wl < 60 + GAIN or wl > 300: continue
            x, y = (c % NX)*C + C//2, (c//NX)*C + C//2
            if not (70 < x < 1080 and 70 < y < 580) or (x < 380 and y < 140): continue
            if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']): continue
            if any(np.hypot(x - t['p'][0], y - t['p'][1]) < 70 for t in lay['turret']): continue
            if np.hypot(x - lay['ship'][0], y - lay['ship'][1]) < 220: continue
            best.append((wl, int(nf), x, y))
    if not best: return []
    DBG['w'] += 1
    best.sort(key=lambda r: -r[0])
    pick = []
    for r in best:
        if all(np.hypot(r[2] - q[2], r[3] - q[3]) > 60 for q in pick): pick.append(r)
        if len(pick) == 3: break
    ex = []
    for (_, nf, gx, gy) in pick:
        ex += finish(dict(lay, fuel=round(nf/60, 4)), [(gx, gy)])
    if ex: DBG['o'] += 1
    return ex


def finish(lay, goals):
    nf = int(round(lay['fuel']*60)); n2max = int(round(nf*S.CAP_RATIO)) + 6
    W2, W1, HL = exact(lay, goals, nf, n2max); SP = exact.SP
    Wf, _, _ = exact(fire_off(lay), goals, nf, n2max)
    ex = []
    for g, (gx, gy) in enumerate(goals):
        base = W2[g].sum()
        if W1[g].sum() > 0 or base == 0: continue
        w0 = circ(W2[g] > 0)*STEPL; fd = abs(Wf[g].sum()/base - 1)
        if os.environ.get('DEB'): print('  dbg', gx, gy, 'w0', w0, 'fd', round(float(fd), 2), int(base), flush=True)
        if w0 < 60 + GAIN or fd < FIRE: continue
        DBG['f'] = DBG.get('f', 0) + 1
        for tr_ in range(LTRY):
            l2 = add_laser(lay, SP[g], (gx, gy))
            if l2 is None: continue
            Wb, Wb1, HLb = exact(l2, [(gx, gy)], nf, n2max)
            b2 = Wb[0].sum()
            if b2 == 0 or Wb1[0].sum() > 0: continue
            wl_ = circ(Wb[0] > 0)*STEPL; ld = 1 - b2/base
            if os.environ.get('DEB'): print('    laser', wl_, round(float(ld), 2), flush=True)
            if not (60 <= wl_ <= WLMAX) or not (w0 - wl_ >= GAIN or ld >= 0.3): continue
            ex.append(('EXACT', lay['fuel'], wl_, w0, round(float(ld), 2), round(float(fd), 2), int(b2), round(float(HLb[0]/b2), 2), gx, gy, json.dumps(l2['turret'][-1])))
            break
    return ex


def gen(rng):
    cp = 1; bp, Rp, st = S.PLANET[cp][:3]
    pp = rng.uniform([250, 160], [700, 480])
    r0 = rng.uniform(bp + 50, Rp*0.95); th = rng.uniform(0, 2*np.pi)
    sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)])
    if not (60 < sx < 1090 and 60 < sy < 590) or (sx < 380 and sy < 140): return None
    vc = np.sqrt(st/r0); spd = vc*rng.uniform(0.7, 1.2); dirn = rng.choice([-1, 1]); tilt = rng.uniform(-0.5, 0.3)
    t = np.array([-np.sin(th), np.cos(th)])*dirn; rad = np.array([np.cos(th), np.sin(th)])
    v = (t*np.cos(tilt) + rad*np.sin(tilt))*spd
    fuel = float(rng.choice([0.75, 1.0])); nf = int(round(fuel*60))
    lay = dict(fuel=fuel, ship=[round(sx), round(sy)], v0=[round(v[0]), round(v[1])], planets=[dict(cls=cp, p=[round(pp[0]), round(pp[1])])],
               G=None, star=None, turret=[])
    a = int(rng.integers(4, 50)); n = nf

    def path(l):
        o = S.run(l, [a], [a + n], L=0, maxf=MAXF, trace=True)
        P = np.array([(t_[0][0], t_[1][0]) for t_ in o['tr']]); end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(P)
        return P, min(end, len(P))
    P, end = path(lay)
    # 화염 행성: 밀기 뒤 길 곁(열 영역 경계가 길에서 -30~+60)
    jf = int(rng.integers(a + n, a + n + 120))
    if jf + 2 >= end: return None
    q = P[jf]; tv = P[jf + 1] - P[jf - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
    fc = int(rng.choice([0, 1])); bf = S.PLANET[fc][0]
    fstart = rng.random() < FSTART
    off = rng.choice([-1, 1])*(bf + S.HEAT_MARGIN + float(rng.uniform(-70, 30 if not fstart else 60)))
    fp = q + nv*off
    if not (90 < fp[0] < 1060 and 90 < fp[1] < 560) or np.hypot(*(fp - pp)) < bp + bf + 140: return None
    if fstart:  # 출발 행성이 화염(오래 머물면 열), 둘째 행성은 일반
        lay['planets'][0]['ab'] = 'fire'; lay['planets'].append(dict(cls=fc, p=[round(fp[0]), round(fp[1])]))
    else:
        lay['planets'].append(dict(cls=fc, p=[round(fp[0]), round(fp[1])], ab='fire'))
    P, end = path(lay)
    # 캡슐 길: 화염 행성에 가장 가까운 길 자리 ± 20프레임을 가로지름
    if end < a + n + 10: return None
    hp = pp if fstart else fp
    d = np.hypot(P[:end, 0] - hp[0], P[:end, 1] - hp[1]); jc = int(np.argmin(d[a:end]) + a) + int(rng.integers(-20, 21))
    if jc < a + n//2 or jc + 2 >= end: return None
    q = P[jc]; tv = P[jc + 1] - P[jc - 1]; tv = tv/(np.hypot(*tv) + 1e-9)
    if not (80 < q[0] < 1070 and 80 < q[1] < 570): return None
    dev = rng.choice([-1, 1])*float(rng.uniform(np.pi/4, np.pi/2))
    ang = np.arctan2(tv[1], tv[0]) + dev; bd = np.array([np.cos(ang), np.sin(ang)])
    d0 = float(rng.uniform(150, 380)); tp = q - bd*d0
    if not (30 < tp[0] < 1122 and 30 < tp[1] < 618): return None
    reach = d0 + float(rng.uniform(80, 240)); e = tp + bd*reach
    if np.hypot(*(tp - np.asarray(lay['ship']))) < 80: return None
    if not seg_clear(tp, e, lay['planets'], margin=-10): return None
    lay['turret'].append(dict(p=[round(tp[0]), round(tp[1])], kind='tanker', aim=round(float(np.degrees(ang)), 1), reach=round(reach), period=PER,
                              phase=round(float(rng.integers(0, PER))/60, 4)))
    return lay


LTRY = int(os.environ.get('LTRY', 6)); RNG = np.random.default_rng(0)


def add_laser(lay, paths, G):
    # 레이저: WIN 궤적 하나의 Goal 앞 20~90프레임 자리를 가로지름
    rng = RNG; P = paths[int(rng.integers(len(paths)))]
    if len(P) < 30: return None
    jl = len(P) - int(rng.integers(20, min(90, len(P) - 3))); q = P[jl]; tv = P[jl + 1] - P[jl - 1]; tv = tv/(np.hypot(*tv) + 1e-9)
    if not (60 < q[0] < 1090 and 60 < q[1] < 590): return None
    tp = np.asarray(lay['turret'][0]['p'])
    dev = rng.choice([-1, 1])*float(rng.uniform(np.pi/3, np.pi/2))
    ang = np.arctan2(tv[1], tv[0]) + dev; bd = np.array([np.cos(ang), np.sin(ang)])
    d0 = float(rng.uniform(100, 260)); lp = q - bd*d0
    if not (30 < lp[0] < 1122 and 30 < lp[1] < 618): return None
    reach = d0 + float(rng.uniform(60, 200)); e = lp + bd*reach
    if not seg_clear(lp, e, lay['planets'], margin=-10): return None
    if any(np.hypot(*(lp - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 40 for p in lay['planets']): return None
    if np.hypot(*(lp - np.asarray(lay['ship']))) < 80 or np.hypot(*(lp - tp)) < 60: return None
    if np.hypot(lp[0] - G[0], lp[1] - G[1]) < 70: return None
    return dict(lay, turret=lay['turret'] + [dict(p=[round(lp[0]), round(lp[1])], kind='laser', aim=round(float(np.degrees(ang)), 1), reach=round(reach), period=PER,
                              phase=round(float(rng.integers(0, PER))/60, 4))])


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); kk = 0
    while time.time() - t0 < secs:
        lay = gen(rng)
        if lay is None: continue
        kk += 1; DBG['n'] = kk; cs = score(lay)
        if cs: print(cs, json.dumps(lay), flush=True)
    print('n', kk, DBG, 'time', round(time.time() - t0, 1))
