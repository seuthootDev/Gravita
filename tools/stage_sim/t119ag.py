# T119a Stage 71 배치 생성(sim30, t116cg 틀): 출발(행성 M 영향권 안에서 휘며) → 레이저 빔이 출발 뒤 길을 가로지름(판단 ① 출발 박자) →
#  밀기(A, N) → 얼음(서리) 행성 영역을 스침(속도 잃음 → 판단 ③ 길이) → Goal 칸. 구조 캡슐은 얼음 행성 쪽으로 표류(끝 = 표면),
#  기준 길에서 옆으로 OFF px 떨어진 자리를 지나므로 구하려면 길을 바꿔야(선택). 포대 주기 240.
#  L은 실제 출발 프레임으로 돌린다(run(L=L), 캡슐 표류·포대 위상은 절대 프레임).
#  칸 조건(덮음 단계): 방치·꾹(A 0)·톡 WIN 0, 출발 창 ≥ 60, 레이저 무효 WIN·창이 달라짐, 서리 무효 WIN ≥ 30% 달라짐, 중력 끔 ≤ 25%.
#  정밀(Goal 반경 26+REACH, run의 G): 같은 조건 + 구조 WIN 수.
#  사용: python t119ag.py <seed> <초>   → 줄마다 [EXACT ...] + 배치 json
import os, sys, json, time, numpy as np
import sim30 as S
from t111g import circ, bands, seg_clear
from t116ag import C, NX, NY, DISK, GR
PER = 240
STEPL = int(os.environ.get('STEPL', 10)); Ls = np.arange(0, PER, STEPL)
AST = int(os.environ.get('AST', 4)); AMAX = int(os.environ.get('AMAX', 120)); As = np.arange(0, AMAX + 1, AST)
AMIN = int(os.environ.get('AMIN', 10)); CLEAR = float(os.environ.get('CLEAR', 20)); MAXF = int(os.environ.get('MAXF', 900))
NST = int(os.environ.get('NST', 3)); NB = int(os.environ.get('NB', 2)); WLMAX = int(os.environ.get('WLMAX', 200))
LDIF = float(os.environ.get('LDIF', 0.3)); FDIF = float(os.environ.get('FDIF', 0.3)); MINW = int(os.environ.get('MINW', 60))
OFF0 = float(os.environ.get('OFF0', 10)); OFF1 = float(os.environ.get('OFF1', 60)); MINR = int(os.environ.get('MINR', 5)); HOLDR = float(os.environ.get('HOLDR', 0.1))
FLO = float(os.environ.get('FLO', -100)); FHI = float(os.environ.get('FHI', 0))
DBG = dict(n=0, c=0, w=0, l=0, f=0, o=0, ex=0)


def grid(nf):
    Ns = np.unique(np.r_[0, 2, np.arange(0, nf + 1, NST), nf])
    AA, NN = np.meshgrid(As, Ns, indexing='ij')
    return Ns, AA.ravel(), NN.ravel()


def off(lay, key, cond):
    return dict(lay, **{key: [dict(t, item='ability_off') if cond(t) else t for t in lay[key]]})


def laser_off(lay): return off(lay, 'turret', lambda t: t['kind'] == 'laser')
def frost_off(lay): return off(lay, 'planets', lambda p: p.get('ab') == 'ice')


def runL(lay, L, AA, NN, **kw):
    return S.run(lay, AA + L, AA + NN + L, L=int(L), maxf=int(L) + MAXF, **kw)


def cover(lay, AA, NN, clear=False, **kw):
    out = []
    for L in Ls:
        o = runL(dict(lay, G=None, star=None), L, AA, NN, trace=True, **kw)
        V = np.zeros((len(AA), NY, NX), bool); dead = o['fr'] - L
        T_ = np.array(o['tr']).reshape(-1, 5, len(AA)); X = T_[:, 0, :]; Y = T_[:, 1, :]
        for f in range(X.shape[0]):
            x = X[f]; y = Y[f]
            alive = (o['fr'] == 0) | (f < dead - 1)
            ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C); idx = np.where(ins)[0]
            V[idx, (y[idx]//C).astype(int), (x[idx]//C).astype(int)] = True
        D = np.zeros_like(V)
        for dy, dx in DISK: D |= np.roll(np.roll(V, dy, 1), dx, 2)
        D = D.reshape(len(AA), -1)
        if clear and X.shape[0]:
            ok = np.ones(len(AA), bool)
            al = np.arange(X.shape[0])[:, None] < np.where(o['fr'] > 0, dead - 1, 10**6)[None, :]
            for p in lay['planets']:
                dm = np.where(al, np.hypot(X - p['p'][0], Y - p['p'][1]), 1e9).min(0); ok &= dm >= S.PLANET[p['cls']][0] + CLEAR
            D &= ok[:, None]
        out.append(D)
    return np.array(out)


def exact(lay, G, AA, NN, **kw):
    W = np.zeros((len(Ls), len(AA)), bool); R = np.zeros_like(W)
    for i, L in enumerate(Ls):
        o = runL(dict(lay, G=list(G), star=None), L, AA, NN, **kw)
        W[i] = o['res'] == 1; R[i] = o['resc']
    return W, R


def score(lay):
    DBG['n'] += 1
    nf = int(round(lay['fuel']*60)); Ns, AA, NN = grid(nf); sh = (len(Ls), len(As), len(Ns))
    M = cover(lay, AA, NN, clear=True).reshape(*sh, -1); M0 = cover(lay, AA, NN).reshape(*sh, -1)
    bad0 = M0[:, :, 0].any((0, 1)) | M0[:, 0, -1].any(0) | M0[:, :, 1].any((0, 1))
    cand = M.any((0, 1, 2)) & ~bad0
    nm_ = M.reshape(len(Ls)*len(AA), -1).sum(0)
    if not cand.any(): return []
    DBG['c'] += 1
    win = M.any((1, 2)); wl = np.array([circ(win[:, c]) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    cand &= (wl >= 60) & (wl <= WLMAX)
    if not cand.any(): return []
    DBG['w'] += 1
    Ml = cover(laser_off(lay), AA, NN).reshape(*sh, -1)
    wll = np.array([circ(Ml[..., c].any((1, 2))) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    nl = Ml.reshape(len(Ls)*len(AA), -1).sum(0)
    cand &= (wll >= wl + 40) | (np.abs(nl/np.maximum(nm_, 1) - 1) >= LDIF)
    if not cand.any(): return []
    DBG['l'] += 1
    Mf = cover(frost_off(lay), AA, NN).reshape(len(Ls)*len(AA), -1).sum(0)
    cand &= np.abs(Mf/np.maximum(nm_, 1) - 1) >= FDIF
    if not cand.any(): return []
    DBG['f'] += 1
    Mg = cover(lay, AA, NN, grav=False).reshape(len(Ls)*len(AA), -1).sum(0)
    out = []
    for c in np.where(cand)[0]:
        x, y = (c % NX)*C + 12, (c//NX)*C + 12
        if not (70 < x < 1080 and 70 < y < 580) or (x < 380 and y < 140): continue
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']): continue
        if any(np.hypot(x - t['p'][0], y - t['p'][1]) < 70 for t in lay['turret']): continue
        if np.hypot(x - lay['ship'][0], y - lay['ship'][1]) < 180 or Mg[c] > 0.25*nm_[c]: continue
        b = bands(As[M[..., c].any((0, 2))], AST)
        if len(b) > NB or b[0][0] < AMIN: continue
        out.append((float(min(wl[c], 150)/3 + min(abs(Mf[c]/max(nm_[c], 1) - 1), 2)*20 + min(abs(nl[c]/max(nm_[c], 1) - 1), 1.5)*20), x, y))
    out.sort(key=lambda r: -r[0]); out = out[:4]
    if not out: return []
    DBG['o'] += 1
    ex = []
    for _, gx, gy in out:
        W, R = exact(lay, (gx, gy), AA, NN); W = W.reshape(sh); R = R.reshape(sh)
        base = int(W.sum())
        if base < MINW or W[:, :, 0].any() or W[:, 0, -1].any() or W[:, :, 1].any(): continue
        w0 = circ(W.any((1, 2)))*STEPL
        if w0 < 60: continue
        Wl, _ = exact(laser_off(lay), (gx, gy), AA, NN); Wf, _ = exact(frost_off(lay), (gx, gy), AA, NN)
        wl_ = circ(Wl.reshape(sh).any((1, 2)))*STEPL; ld = Wl.sum()/base - 1; fd = Wf.sum()/base - 1
        if os.environ.get('DEB'): print(' ex', gx, gy, w0, base, wl_, round(float(ld), 2), round(float(fd), 2), int(R.sum()), flush=True)
        if not (wl_ >= w0 + 40 or abs(ld) >= LDIF) or abs(fd) < FDIF: continue
        nr = int(R.sum()); nwr = int((W & ~R).sum())
        if nr < MINR or nwr < MINW: continue
        DBG['ex'] += 1
        ab = bands(As[W.any((0, 2))], AST)
        if ab[0][0] < AMIN: continue
        NNg = np.broadcast_to(Ns, sh); hold = int(W[:, :, -1].sum()); nhi = int(NNg[W].max())
        if hold > HOLDR*base: continue
        nr_m = float(NNg[R].mean()); nw_m = float(NNg[W & ~R].mean())
        ex.append(('EXACT', lay['fuel'], w0, base, wl_, round(float(ld), 2), round(float(fd), 2), 'resc', nr, nwr, 'hold', hold, 'nhi', nhi, 'Nm', round(nw_m, 1), round(nr_m, 1),
                   bands(As[W.any((0, 2))], AST), bands(Ns[W.any((0, 1))], NST), gx, gy))
    return ex


def gen(rng):
    cp = 1; bp, Rp, st = S.PLANET[cp][:3]
    pp = rng.uniform([280, 170], [850, 480])
    r0 = rng.uniform(bp + 50, Rp*0.95); th = rng.uniform(0, 2*np.pi)
    sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)])
    if not (60 < sx < 1090 and 60 < sy < 590) or (sx < 380 and sy < 140): return None
    vc = np.sqrt(st/r0); spd = vc*rng.uniform(0.7, 1.2); dirn = rng.choice([-1, 1]); tilt = rng.uniform(-0.5, 0.3)
    t = np.array([-np.sin(th), np.cos(th)])*dirn; rad = np.array([np.cos(th), np.sin(th)])
    v = (t*np.cos(tilt) + rad*np.sin(tilt))*spd
    fuel = float(rng.choice([0.75, 1.0])); nf = int(round(fuel*60))
    lay = dict(fuel=fuel, ship=[round(sx), round(sy)], v0=[round(v[0]), round(v[1])], planets=[dict(cls=cp, p=[round(pp[0]), round(pp[1])])],
               G=None, star=None, turret=[], rescue=[])
    a = int(rng.integers(AMIN, 70)); n = int(rng.choice([nf, nf*2//3]))

    def path(l):
        o = S.run(l, [a], [a + n], L=0, maxf=MAXF, trace=True)
        P = np.array(o['tr'])[:, :2, 0]; end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(P)
        return P, min(end, len(P))
    P, end = path(lay)
    # 얼음 행성: 밀기 뒤 길 곁(서리 영역 경계가 길에서 FLO~FHI → 길이 영역을 스침)
    jf = int(rng.integers(a + n, a + n + 120))
    if jf + 2 >= end: return None
    q = P[jf]; tv = P[jf + 1] - P[jf - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
    fc = int(rng.choice([0, 1])); bf = S.PLANET[fc][0]
    fp = q + nv*rng.choice([-1, 1])*(bf + S.FROST_MARGIN + float(rng.uniform(FLO, FHI)))
    if not (90 < fp[0] < 1060 and 90 < fp[1] < 560) or np.hypot(*(fp - pp)) < bp + bf + 140: return None
    lay['planets'].append(dict(cls=fc, p=[round(fp[0]), round(fp[1])], ab='ice'))
    P, end = path(lay)
    # 레이저: 출발 뒤 ~ 밀기 끝 길 한 점을 가로지름
    j0 = int(rng.integers(5, a + n + 20))
    if j0 + 2 >= end: return None
    q = P[j0]; tv = P[j0 + 1] - P[j0 - 1]; tv = tv/(np.hypot(*tv) + 1e-9)
    if not (80 < q[0] < 1070 and 80 < q[1] < 570): return None
    ang = np.arctan2(tv[1], tv[0]) + rng.choice([-1, 1])*(np.pi/2 + rng.uniform(-0.6, 0.6)); bd = np.array([np.cos(ang), np.sin(ang)])
    d0 = float(rng.uniform(100, 260)); tp = q - bd*d0
    if not (40 < tp[0] < 1110 and 40 < tp[1] < 608): return None
    reach = d0 + float(rng.uniform(80, 260)); e = tp + bd*reach
    if not seg_clear(tp, e, lay['planets'], margin=12): return None
    if any(np.hypot(*(tp - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 40 for p in lay['planets']): return None
    if np.hypot(*(tp - np.asarray(lay['ship']))) < 70: return None
    lay['turret'] = [dict(p=[round(tp[0]), round(tp[1])], kind='laser', aim=round(float(np.degrees(ang)), 1), reach=round(reach), period=PER,
                          phase=round(float(rng.integers(0, PER))/60, 4))]
    if int(S.run(lay, [0], [0], L=0, maxf=1800)['res'][0]) in (0, 1): return None  # 방치는 실패해야
    # 구조 캡슐: 기준 길(L0 출발) jr 프레임 자리에서 옆으로 OFF 떨어진 점을 그 절대 프레임에 지나 얼음 행성으로 표류(끝 = 표면)
    if min(jf + 30, end - 2) <= a + 1: return None
    L0 = int(rng.integers(0, PER)); jr = int(rng.integers(a, min(jf + 30, end - 2)))
    q = P[jr]; tv = P[jr + 1] - P[jr - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
    qc = q + nv*rng.choice([-1, 1])*float(rng.uniform(OFF0, OFF1))
    dv = fp - qc; dist = float(np.hypot(*dv))
    if dist < bf + 30: return None
    dv = dv/dist; dt = S.RESCUE_SPEED*(L0 + jr)/60.0; cp0 = qc - dv*dt
    if not (40 < cp0[0] < 1110 and 40 < cp0[1] < 608): return None
    if any(np.hypot(*(cp0 - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 30 for p in lay['planets']): return None
    lay['rescue'] = [dict(p=[round(float(cp0[0]), 1), round(float(cp0[1]), 1)], ang=round(float(np.degrees(np.arctan2(dv[1], dv[0]))), 1),
                          len=round(dist + dt - bf, 1))]
    return lay


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time()
    while time.time() - t0 < secs:
        lay = gen(rng)
        if lay is None: continue
        cs = score(lay)
        if cs: print(cs, json.dumps(lay), flush=True)
    print('n', DBG, 'time', round(time.time() - t0, 1))
