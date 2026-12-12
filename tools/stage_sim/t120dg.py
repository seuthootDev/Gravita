# T120d Stage 79 배치 생성(sim31, t119dg 틀): 우주선이 마그네타(건 목표, cls 0/1) 곁을 지나감. 중력건(강화 ×1.5, 주기 PER, 효과 180f)이 마그네타를 쏨 →
#  강화된 3초 안에 지나야 크게 휨(판단 ① 출발). 빙결탄(주기 FP 중 하나) 길이 마그네타 앞 기준 길을 가로지름 → 맞으면 30f 늦어 창을 놓침,
#  밀기 시작 A로 탄을 비킴(판단 ②). 마그네타 자기장 영역이 길을 꺾고(꺾임 = 영역 안 시간 = 길이 N, 판단 ③), 꺾인 뒤 길을 레이저 빔 문이 가로지름.
#  마그네타 능력 무효 = 지름길(WIN ×BMUL 이상). 칸 조건: 방치(모든 L)·꾹(A 0)·톡 WIN 0, 출발 창 60~WMAXR×PER, 건 무효 WIN ≤ 1−LDIF,
#   |빙결 무효 −1| ≥ FDIF, |레이저 무효 −1| ≥ ODIF, 마그네타 무효 ≥ BMUL배, 중력 끔 ≤ 25%, 폭 NWID.
#  사용: python t120dg.py <seed> <초>   → 줄마다 [EXACT ...] + 배치 json
import os, sys, json, time, numpy as np
import sim31 as S
from t111g import circ, bands, seg_clear
from t116ag import C, NX, NY, DISK, GR
PER = int(os.environ.get('PER', 300)); FPS = [int(x) for x in os.environ.get('FP', '150,300').split(',')]
LPS = [int(x) for x in os.environ.get('LP', '150,300').split(',')]
STEPL = int(os.environ.get('STEPL', 10)); Ls = np.arange(0, PER, STEPL)
AST = int(os.environ.get('AST', 4)); AMAX = int(os.environ.get('AMAX', 100)); As = np.arange(0, AMAX + 1, AST)
AMIN = int(os.environ.get('AMIN', 6)); CLEAR = float(os.environ.get('CLEAR', 20)); MAXF = int(os.environ.get('MAXF', 900))
NST = int(os.environ.get('NST', 3)); NB = int(os.environ.get('NB', 2)); WLMAX = int(os.environ.get('WLMAX', 220))
LDIF = float(os.environ.get('LDIF', 0.3)); FDIF = float(os.environ.get('FDIF', 0.3)); ODIF = float(os.environ.get('ODIF', 0.3))
BMUL = float(os.environ.get('BMUL', 1.5)); MINW = int(os.environ.get('MINW', 60)); WMAXR = float(os.environ.get('WMAXR', 0.6))
HOLDR = float(os.environ.get('HOLDR', 0.1)); HOLDA = float(os.environ.get('HOLDA', 0.25)); NWID = float(os.environ.get('NWID', 1.8))
DBG = dict(n=0, c=0, w=0, l=0, f=0, o=0, ex=0)
RS = dict(pos=0, pl=0, tu=0, sh=0, mg=0, band=0, amin=0, wid=0, idle=0)


RUNW = float(os.environ.get('RUNW', 5)); RFR = float(os.environ.get('RFR', 0.3))


def runlen(W):  # (L, A)마다 N 방향 WIN 런의 평균 길이(프레임)
    X = W.reshape(-1, W.shape[-1]).astype(np.int8); X = X[X.any(1)]
    if not len(X): return 0.0
    d = np.diff(np.pad(X, ((0, 0), (1, 1))), axis=1)
    return float(X.sum()/max((d == 1).sum(), 1))


def grid(nf):
    Ns = np.unique(np.r_[0, 2, np.arange(0, nf + 1, NST), nf])
    AA, NN = np.meshgrid(As, Ns, indexing='ij')
    return Ns, AA.ravel(), NN.ravel()


def toff(lay, kind): return dict(lay, turret=[dict(t, item='ability_off') if t['kind'] == kind else t for t in lay['turret']])
def gun_off(lay): return toff(lay, 'gun')
def frz_off(lay): return toff(lay, 'freeze')
def bh_off(lay): return toff(lay, 'laser')
def bh_down(lay): return dict(lay, planets=[dict(p, item='ability_off') if p.get('ab') == 'magnetar' else p for p in lay['planets']])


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


XMAXF = int(os.environ.get('XMAXF', 1500)); FASTF = int(os.environ.get('FASTF', 480)); FASTR = float(os.environ.get('FASTR', 0.85))


def exact(lay, G, AA, NN, **kw):
    W = np.zeros((len(Ls), len(AA)), bool); Z = np.zeros_like(W); F = np.zeros_like(W)
    for i, L in enumerate(Ls):
        o = S.run(dict(lay, G=list(G), star=None), AA + L, AA + NN + L, L=int(L), maxf=int(L) + XMAXF, **kw)
        W[i] = o['res'] == 1; Z[i] = o['frz_n'] > 0; F[i] = W[i] & (o['fr'] - L <= FASTF)
    exact.F = F
    return W, Z


def score(lay):
    DBG['n'] += 1
    nf = int(round(lay['fuel']*60)); Ns, AA, NN = grid(nf); sh = (len(Ls), len(As), len(Ns)); K = len(Ls)*len(AA)
    M = cover(lay, AA, NN, clear=True).reshape(*sh, -1); M0 = cover(lay, AA, NN).reshape(*sh, -1)
    bad0 = M0[:, :, 0].any((0, 1)) | M0[:, 0, -1].any(0) | M0[:, :, 1].any((0, 1))
    cand = M.any((0, 1, 2)) & ~bad0
    nm_ = M.reshape(K, -1).sum(0)
    hA = M[:, :, -1].sum((0, 1))/np.maximum(M.any(2).sum((0, 1)), 1); cand &= hA <= HOLDA + 0.1
    if not cand.any(): return []
    DBG['c'] += 1
    cLc = M.sum((1, 2)); win = cLc >= RFR*cLc.max(0, keepdims=True); win &= cLc > 0
    wl = np.array([circ(win[:, c]) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    cand &= (wl >= 60) & (wl <= WLMAX)
    if not cand.any(): return []
    DBG['w'] += 1
    for c in np.where(cand)[0]:
        if M[..., c].sum()/max(M[..., c].any(2).sum(), 1) < NWID: cand[c] = False
    if not cand.any(): return []
    DBG['wid'] = DBG.get('wid', 0) + 1
    nl = cover(gun_off(lay), AA, NN).reshape(K, -1).sum(0)
    if os.environ.get('DEB') == '3': print('  gunr', np.round(np.sort(nl[cand]/np.maximum(nm_[cand], 1))[:5], 2), flush=True)
    cand &= (nl/np.maximum(nm_, 1) - 1 <= -LDIF)
    if not cand.any(): return []
    DBG['l'] += 1
    DBG['g'] = DBG.get('g', 0) + 1
    nfz = cover(frz_off(lay), AA, NN).reshape(K, -1).sum(0)
    if os.environ.get('DEB') == '3': print('  frz', np.round(np.sort(nfz[cand]/np.maximum(nm_[cand], 1))[:5], 2), flush=True)
    cand &= np.abs(nfz/np.maximum(nm_, 1) - 1) >= FDIF
    if not cand.any(): return []
    DBG['z'] = DBG.get('z', 0) + 1
    nbd = cover(bh_down(lay), AA, NN, clear=True).reshape(K, -1).sum(0)
    if os.environ.get('DEB') == '3': print('  mgoff', np.round(np.sort(nbd[cand]/np.maximum(nm_[cand], 1))[-5:], 2), flush=True)
    cand &= nbd/np.maximum(nm_, 1) >= BMUL
    if not cand.any(): return []
    DBG['b'] = DBG.get('b', 0) + 1
    KL = int(os.environ.get('KL', 12)); got = False
    for _k in range(KL * 4):
        t = mk_laser(lay, RNG[0])
        if t is None: continue
        layL = dict(lay, turret=lay['turret'] + [t])
        nL = cover(layL, AA, NN, clear=True).reshape(K, -1).sum(0)
        ok = cand & (np.abs(nL/np.maximum(nm_, 1) - 1) >= ODIF) & (nL >= 0.3*nm_)
        if ok.any():
            lay = layL; cand = ok; got = True; break
        KL -= 1
        if KL <= 0: break
    if not got: return []
    M = cover(lay, AA, NN, clear=True).reshape(*sh, -1); nm_ = M.reshape(K, -1).sum(0)
    nbd = cover(bh_down(lay), AA, NN, clear=True).reshape(K, -1).sum(0)
    nl = cover(gun_off(lay), AA, NN).reshape(K, -1).sum(0); nfz = cover(frz_off(lay), AA, NN).reshape(K, -1).sum(0)
    cand &= (nbd/np.maximum(nm_, 1) >= BMUL) & (nm_ > 0)
    if not cand.any(): return []
    DBG['f'] += 1
    Mg = cover(lay, AA, NN, grav=False).reshape(K, -1).sum(0)
    out = []
    if os.environ.get('DEB'):
        cc = np.where(cand)[0]; wd = [M[..., c].sum()/max(M[..., c].any(2).sum(), 1) for c in cc]
        print(' cand', len(cc), 'wid max', round(max(wd), 2) if wd else 0, 'fuel', lay['fuel'], 'fper', lay['turret'][1]['period'], flush=True)
    for c in np.where(cand)[0]:
        x, y = (c % NX)*C + 12, (c//NX)*C + 12
        if not (50 < x < 1100 and 50 < y < 600) or (x < 380 and y < 140):
            RS['pos'] += 1; RS.setdefault('posl', []).append((int(x), int(y))); continue
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']): RS['pl'] += 1; continue
        if any(np.hypot(x - t['p'][0], y - t['p'][1]) < 70 for t in lay['turret']): RS['tu'] += 1; continue
        if np.hypot(x - lay['ship'][0], y - lay['ship'][1]) < 180: RS['sh'] += 1; continue
        if Mg[c] > 0.25*nm_[c]: RS['mg'] += 1; continue
        if M[..., c].sum()/max(M[..., c].any(2).sum(), 1) < NWID: RS['wid'] += 1; continue
        b = bands(As[M[..., c].any((0, 2))], AST)
        if len(b) > NB: RS['band'] += 1; continue
        if b[0][0] < AMIN: RS['amin'] += 1; continue
        r = lambda v: v/max(nm_[c], 1)
        out.append((float(min(wl[c], 150)/3 + min(r(nbd[c]), 4)*6 + min(abs(r(nfz[c]) - 1), 1.5)*15 + min(abs(r(nl[c]) - 1), 1)*10), x, y))
    score.lay = lay
    out.sort(key=lambda r_: -r_[0]); out = out[:int(os.environ.get('TOPK', 3))]
    if not out: return []
    DBG['o'] += 1
    Ns = np.arange(0, nf + 1); AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel(); sh = (len(Ls), len(As), len(Ns))
    ex = []
    for _, gx, gy in out:
        W, Z = exact(lay, (gx, gy), AA, NN); W = W.reshape(sh); Z = Z.reshape(sh)
        base = int(W.sum()); fr_ = exact.F.sum()/max(base, 1)
        if os.environ.get('DEB'): print('  fast', round(float(fr_), 2), 'base', base, 'G', gx, gy, 'LAY', json.dumps(lay), flush=True)
        if fr_ < FASTR: continue
        if base < MINW or W[:, :, :3].any() or W[:, 0, -1].any(): continue
        cL = W.sum((1, 2)); w0 = circ(cL >= RFR*cL.max())*STEPL
        if w0 < 60 or circ(W.any((1, 2)))*STEPL > WMAXR*PER: continue
        dd = {}
        for nm, fn in (('gun', gun_off), ('frz', frz_off), ('bhd', bh_down), ('bho', bh_off)):
            Wv, _ = exact(fn(lay), (gx, gy), AA, NN); dd[nm] = round(float(Wv.sum()/base), 2)
        Wa, _ = exact(lay, (gx, gy), AA, NN, ally=True)
        if os.environ.get('DEB'): print(' ex', gx, gy, w0, base, dd, int((W & Z).sum()), json.dumps(lay) if os.environ.get('DEB') == '2' else '', flush=True)
        if dd['gun'] - 1 > -LDIF or abs(dd['frz'] - 1) < FDIF or dd['bhd'] < BMUL or abs(dd['bho'] - 1) < ODIF: continue
        DBG['ex'] += 1
        ab = bands(As[W.any((0, 2))], AST)
        if ab[0][0] < AMIN: continue
        NNg = np.broadcast_to(Ns, sh); hold = int(W[:, :, -1].sum())
        if hold > HOLDR*base: continue
        rl = runlen(W)
        if os.environ.get('DEB'): print('  runlen', round(rl, 2), flush=True)
        if rl < RUNW: continue
        la = W.any(2); hla = W[:, :, -1]
        if hla.sum() > HOLDA*la.sum(): continue
        ex.append(('EXACT', lay['fuel'], w0, base, dd, 'frzWIN', int((W & Z).sum()), 'ally', int(Wa.sum()), 'hold', hold,
                   'holdA', round(float(hla.sum()/max(la.sum(), 1)), 2), 'run', round(rl, 1), 'Nm', round(float(NNg[W].mean()), 1),
                   ab, bands(Ns[W.any((0, 1))], NST), gx, gy))
    return ex


CTX = {}
RNG = [None]


def mk_laser(lay, rng):
    P = CTX['P']; inz = CTX['inz']; end = CTX['end']; sx = CTX['sx']; sy = CTX['sy']; pp = CTX['pp']; zr = CTX['zr']
    j0 = int(inz[-1]) + int(rng.integers(5, 70))
    if j0 + 2 >= end: return None
    q = P[j0]; tv = P[j0 + 1] - P[j0 - 1]; tv = tv/(np.hypot(*tv) + 1e-9)
    if not (80 < q[0] < 1070 and 80 < q[1] < 570): return None
    ang = np.arctan2(tv[1], tv[0]) + rng.choice([-1, 1])*(np.pi/2 + rng.uniform(-0.5, 0.5)); bd = np.array([np.cos(ang), np.sin(ang)])
    d0 = float(rng.uniform(100, 240)); tp = q - bd*d0
    if not (40 < tp[0] < 1110 and 40 < tp[1] < 608): return None
    reach = d0 + float(rng.uniform(100, 260)); e = tp + bd*reach
    if not seg_clear(tp, e, lay['planets'], margin=S.MGR_MARGIN): return None
    if np.hypot(*(tp - pp)) < zr + 30 or any(np.hypot(*(tp - np.asarray(t['p']))) < 70 for t in lay['turret']) or np.hypot(*(tp - [sx, sy])) < 90: return None
    lp = int(rng.choice(LPS))
    return dict(p=[round(tp[0]), round(tp[1])], kind='laser', aim=round(float(np.degrees(ang)), 1), reach=round(reach), period=lp,
                phase=round(float(rng.integers(0, lp))/60, 4))


def gen(rng):
    cp = int(rng.choice([int(x) for x in os.environ.get('CP', '0,1').split(',')])); bp, Rp, st = S.PLANET[cp][:3]; zr = bp + S.MGR_MARGIN
    pp = rng.uniform([330, 180], [820, 470])
    th = rng.uniform(0, 2*np.pi); r0 = rng.uniform(zr + 60, Rp + 160)
    sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)])
    if not (60 < sx < 1090 and 60 < sy < 590): return None
    imp = rng.uniform(zr + float(os.environ.get('IMP0', -10)), zr + float(os.environ.get('IMP1', 90)))*rng.choice([-1, 1]); spd = rng.uniform(float(os.environ.get('V0', 140)), float(os.environ.get('V1', 260)))
    to = (pp - np.array([sx, sy]))/r0; nrm = np.array([-to[1], to[0]])
    aim = pp + nrm*imp - np.array([sx, sy]); v = aim/np.hypot(*aim)*spd
    fuel = float(rng.choice([0.5, 0.75, 1.0])); nf = int(round(fuel*60))
    lay = dict(fuel=fuel, ship=[round(sx), round(sy)], v0=[round(v[0]), round(v[1])],
               planets=[dict(cls=cp, p=[round(pp[0]), round(pp[1])], ab='magnetar', spin=int(rng.choice([-1, 1])), phase=round(float(rng.integers(0, S.SGR_PERIOD))/60, 4))],
               G=None, star=None, turret=[], rescue=[], bh=[], bh_item=[])
    a = int(rng.integers(AMIN, 50)); n = int(rng.integers(nf//3, nf + 1))
    ga = rng.uniform(0, 2*np.pi); dg = rng.uniform(zr + 30, zr + 180); gp = pp + dg*np.array([np.cos(ga), np.sin(ga)])
    if not (40 < gp[0] < 1110 and 40 < gp[1] < 608) or np.hypot(*(gp - [sx, sy])) < 90: return None
    lay['turret'] = [dict(p=[round(gp[0]), round(gp[1])], kind='gun', aim=round(float(np.degrees(ga + np.pi)), 1), reach=round(dg - bp, 1),
                          period=PER, phase=round(float(rng.integers(0, PER))/60, 4), target=0, up=True)]
    if rng.random() < float(os.environ.get('SPINOPP', 0.85)):  # 영역 회전이 중력 휨과 반대(능력 무효 = 지름길)
        tb = []
        for sp_ in (-1, 1):
            lw = dict(lay, planets=[dict(lay['planets'][0], item='gravity_up', spin=sp_)])
            o = S.run(lw, [a], [a + n], L=0, maxf=240, trace=True); T_ = np.array(o['tr'])[:, :, 0]
            k_ = min(len(T_) - 1, max(int(o['fr'][0]) - 2, 1) if o['fr'][0] > 0 else len(T_) - 1)
            v1 = T_[k_, :2] - T_[max(k_ - 2, 0), :2]; h1 = np.arctan2(v1[1], v1[0]); h0 = np.arctan2(lay['v0'][1], lay['v0'][0])
            tb.append(abs((h1 - h0 + np.pi) % (2*np.pi) - np.pi))
        lay['planets'][0]['spin'] = -1 if tb[0] < tb[1] else 1
    lw = dict(lay, planets=[dict(lay['planets'][0], item='gravity_up')])
    o = S.run(lw, [a], [a + n], L=0, maxf=MAXF, trace=True)
    P = np.array(o['tr'])[:, :2, 0]; end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(P); end = min(end, len(P))
    if end < 80: return None
    dd = np.hypot(P[:end, 0] - pp[0], P[:end, 1] - pp[1]); jc = int(dd.argmin())
    if jc < 20 or jc + 40 >= end: return None
    inz = np.where(dd < zr)[0]
    if len(inz) < 5: return None
    # 빙결 포대: 마그네타 영역 앞 기준 길 한 점을 가로지름
    j_in = int(inz[0])
    if j_in < 12: return None
    jf = int(rng.integers(8, j_in - 2))
    q = P[jf]; tv = P[jf + 1] - P[jf - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
    if rng.random() < float(os.environ.get('HEAD', 0.5)):
        ang = np.arctan2(-tv[1], -tv[0]) + rng.choice([-1, 1])*rng.uniform(0.15, 0.45)
    else:
        sd = nv*rng.choice([-1, 1]); ang = np.arctan2(sd[1], sd[0]) + rng.uniform(-0.5, 0.5)
    sd = np.array([np.cos(ang), np.sin(ang)])
    fd = float(rng.uniform(90, 240)); fp = q - sd*fd
    if not (40 < fp[0] < 1110 and 40 < fp[1] < 608) or np.hypot(*(fp - pp)) < zr + 30 or np.hypot(*(fp - gp)) < 60: return None
    fper = int(rng.choice(FPS))
    lay['turret'].append(dict(p=[round(fp[0]), round(fp[1])], kind='freeze', aim=round(float(np.degrees(ang)), 1), reach=round(fd + float(rng.uniform(50, 150)), 1),
                              period=fper, phase=round(float(rng.integers(0, fper))/60, 4)))
    CTX.update(P=P, inz=inz, end=end, sx=sx, sy=sy, pp=pp, zr=zr)
    if not seg_clear(gp, pp - (pp - gp)/dg*bp, [], margin=12): return None
    for L in range(0, PER, 15):  # 방치는 모든 출발 프레임에서 실패해야
        if int(S.run(lay, [0], [0], L=L, maxf=L + 1800)['res'][0]) in (0, 1): RS['idle'] += 1; return None
    return lay


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); RNG[0] = rng; secs = float(sys.argv[2]); t0 = time.time()
    while time.time() - t0 < secs:
        lay = gen(rng)
        if lay is None: continue
        cs = score(lay)
        if cs: print(cs, json.dumps(score.lay), flush=True)
    print('n', DBG, RS, 'time', round(time.time() - t0, 1))
