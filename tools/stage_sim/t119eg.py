# T119e Stage 75 퍼즐 배치 생성(sim30, t119dg 틀): 우주선이 행성 M 곁을 지나감. 중력건(강화 ×1.5, 주기 PER, 효과 180f)이
#  행성 M을 쏨 → 강화된 3초 안에 지나야 휘어 문(오른쪽, 피날레 은하수 길 입구, GR 38)(판단 ① 출발). FRB 행성(주기 180 파면)이
#  기준 길 곁에 있어 파면이 지나는 때 밀기 시작 A가 갈림(판단 ② 파면 박자). 봉인탄 포대 길이 기준 길을 가로지름(맞으면 1초 추진 잠김).
#  길이 N(판단 ③). 구조 캡슐은 기준 길 옆에서 행성 M 표면으로 표류(선택). 지름길 = 행성 제거(gravity_off) WIN ×BMUL 이상.
#  칸 조건: 방치(모든 L)·꾹(A 0)·톡 WIN 0, 출발 창 60~WMAXR×PER, 건 무효 WIN ≤ 1−LDIF, |FRB 무효 −1| ≥ FDIF,
#   |봉인 무효 −1| ≥ SDIF, 행성 제거(둘 중 하나) ≥ BMUL배, 중력 끔 ≤ 25%, 폭 NWID, 문 x ≥ DX0.
#  사용: python t119eg.py <seed> <초>   → 줄마다 [EXACT ...] + 배치 json
import os, sys, json, time, numpy as np
import sim30 as S
from t111g import circ, bands, seg_clear
from t116ag import C, NX, NY, DISK, GR
PER = int(os.environ.get('PER', 360)); FPS = [int(x) for x in os.environ.get('FP', '180,240,360').split(',')]
STEPL = int(os.environ.get('STEPL', 10)); Ls = np.arange(0, PER, STEPL)
AST = int(os.environ.get('AST', 4)); AMAX = int(os.environ.get('AMAX', 100)); As = np.arange(0, AMAX + 1, AST)
AMIN = int(os.environ.get('AMIN', 6)); CLEAR = float(os.environ.get('CLEAR', 20)); MAXF = int(os.environ.get('MAXF', 900))
NST = int(os.environ.get('NST', 3)); NB = int(os.environ.get('NB', 2)); WLMAX = int(os.environ.get('WLMAX', 220))
LDIF = float(os.environ.get('LDIF', 0.3)); FDIF = float(os.environ.get('FDIF', 0.3)); ODIF = float(os.environ.get('ODIF', 0.3))
BMUL = float(os.environ.get('BMUL', 1.5)); MINW = int(os.environ.get('MINW', 60)); WMAXR = float(os.environ.get('WMAXR', 0.6))
HOLDR = float(os.environ.get('HOLDR', 0.1)); HOLDA = float(os.environ.get('HOLDA', 0.25)); NWID = float(os.environ.get('NWID', 1.8))
DBG = dict(n=0, c=0, w=0, l=0, f=0, o=0, ex=0)
RS = dict(pos=0, pl=0, tu=0, sh=0, mg=0, band=0, amin=0, wid=0, idle=0)
SDIF = float(os.environ.get('SDIF', 0.15)); DX0 = float(os.environ.get('DX0', 860)); MINR = int(os.environ.get('MINR', 5))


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
def frz_off(lay): return toff(lay, 'shell')
def frb_off(lay): return dict(lay, planets=[dict(p, item='ability_off') if p.get('ab') == 'frb' else p for p in lay['planets']])
def rm(lay, k): return dict(lay, planets=[dict(p, item='gravity_off') if i == k else p for i, p in enumerate(lay['planets'])])
def bh_off(lay): return frb_off(lay)
def bh_down(lay): return rm(lay, 0)
def rm1(lay): return rm(lay, 1)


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


LsX = np.arange(0, PER, 10); AsX = np.arange(0, int(os.environ.get('AMAXX', 140)) + 1, 2)
XMAXF = int(os.environ.get('XMAXF', 1500)); FASTF = int(os.environ.get('FASTF', 480)); FASTR = float(os.environ.get('FASTR', 0.85))


def exact(lay, G, AA, NN, **kw):
    W = np.zeros((len(LsX), len(AA)), bool); Z = np.zeros_like(W); F = np.zeros_like(W)
    for i, L in enumerate(LsX):
        o = S.run(dict(lay, G=list(G), star=None), AA + L, AA + NN + L, L=int(L), maxf=int(L) + XMAXF, **kw)
        W[i] = o['res'] == 1; Z[i] = o['resc']; F[i] = W[i] & (o['fr'] - L <= FASTF)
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
    cand &= (nl/np.maximum(nm_, 1) - 1 <= -LDIF)
    if not cand.any(): return []
    DBG['l'] += 1
    DBG['g'] = DBG.get('g', 0) + 1
    nfz = cover(frz_off(lay), AA, NN).reshape(K, -1).sum(0)
    cand &= np.abs(nfz/np.maximum(nm_, 1) - 1) >= SDIF
    if not cand.any(): return []
    DBG['z'] = DBG.get('z', 0) + 1
    nbd = np.maximum(cover(bh_down(lay), AA, NN, clear=True).reshape(K, -1).sum(0), cover(rm1(lay), AA, NN, clear=True).reshape(K, -1).sum(0))
    cand &= nbd/np.maximum(nm_, 1) >= BMUL
    if not cand.any(): return []
    DBG['b'] = DBG.get('b', 0) + 1
    nbo = cover(bh_off(lay), AA, NN).reshape(K, -1).sum(0)
    cand &= np.abs(nbo/np.maximum(nm_, 1) - 1) >= FDIF
    if not cand.any(): return []
    DBG['f'] += 1
    Mg = cover(lay, AA, NN, grav=False).reshape(K, -1).sum(0)
    out = []
    if os.environ.get('DEB'):
        cc = np.where(cand)[0]; wd = [M[..., c].sum()/max(M[..., c].any(2).sum(), 1) for c in cc]
        print(' cand', len(cc), 'wid max', round(max(wd), 2) if wd else 0, 'fuel', lay['fuel'], flush=True)
    for c in np.where(cand)[0]:
        x, y = (c % NX)*C + 12, (c//NX)*C + 12
        if not (50 < x < 1110 and 50 < y < 600) or ((1152 - DX0 < x < DX0) and (140 <= y <= 508)): RS['pos'] += 1; continue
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
    out.sort(key=lambda r_: -r_[0]); out = out[:int(os.environ.get('TOPK', 3))]
    if not out: return []
    DBG['o'] += 1
    Ns = np.arange(0, nf + 1); AA, NN = np.meshgrid(AsX, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel(); sh = (len(LsX), len(AsX), len(Ns))
    ex = []
    for _, gx, gy in out:
        W, Z = exact(lay, (gx, gy), AA, NN); W = W.reshape(sh); Z = Z.reshape(sh)
        base = int(W.sum()); fr_ = exact.F.sum()/max(base, 1)
        if os.environ.get('DEB'): print('  fast', round(float(fr_), 2), 'base', base, flush=True)
        if fr_ < FASTR: continue
        if base < MINW or W[:, :, :3].any() or W[:, 0, -1].any(): continue
        cL = W.sum((1, 2)); w0 = circ(cL >= RFR*cL.max())*10
        if w0 < 60 or circ(W.any((1, 2)))*10 > WMAXR*PER: continue
        dd = {}
        for nm, fn in (('gun', gun_off), ('frz', frz_off), ('bhd', bh_down), ('rm1', rm1), ('bho', bh_off)):
            Wv, _ = exact(fn(lay), (gx, gy), AA, NN); dd[nm] = round(float(Wv.sum()/base), 2)
        dd['bhd'] = max(dd['bhd'], dd.pop('rm1'))
        Wa, _ = exact(lay, (gx, gy), AA, NN, ally=True)
        if os.environ.get('DEB'): print(' ex', gx, gy, w0, base, dd, int((W & Z).sum()), json.dumps(lay) if os.environ.get('DEB') == '2' else '', flush=True)
        if dd['gun'] - 1 > -LDIF or abs(dd['frz'] - 1) < SDIF or dd['bhd'] < BMUL or abs(dd['bho'] - 1) < FDIF: continue
        if int(Z.sum()) < MINR: continue
        DBG['ex'] += 1
        ab = bands(AsX[W.any((0, 2))], 2)
        if ab[0][0] < AMIN: continue
        NNg = np.broadcast_to(Ns, sh); hold = int(W[:, :, -1].sum())
        if hold > HOLDR*base: continue
        rl = runlen(W)
        if os.environ.get('DEB'): print('  runlen', round(rl, 2), flush=True)
        if rl < RUNW: continue
        la = W.any(2); hla = W[:, :, -1]
        if hla.sum() > HOLDA*la.sum(): continue
        ex.append(('EXACT', lay['fuel'], w0, base, dd, 'resc', int(Z.sum()), 'ally', int(Wa.sum()), 'hold', hold,
                   'holdA', round(float(hla.sum()/max(la.sum(), 1)), 2), 'run', round(rl, 1), 'Nm', round(float(NNg[W].mean()), 1),
                   ab, bands(Ns[W.any((0, 1))], NST), gx, gy))
    return ex


def gen(rng):
    cp = 1; bp, Rp, st = S.PLANET[cp][:3]
    pp = rng.uniform([280, 180], [700, 470])
    th = rng.uniform(0, 2*np.pi); r0 = rng.uniform(Rp + 40, Rp + 260)
    sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)])
    if not (60 < sx < 1090 and 60 < sy < 590): return None
    imp = rng.uniform(bp + 30, Rp*0.8)*rng.choice([-1, 1]); spd = rng.uniform(float(os.environ.get('V0', 160)), float(os.environ.get('V1', 300)))
    to = (pp - np.array([sx, sy]))/r0; nrm = np.array([-to[1], to[0]])
    aim = pp + nrm*imp - np.array([sx, sy]); v = aim/np.hypot(*aim)*spd
    fuel = float(rng.choice([0.5, 0.75, 1.0])); nf = int(round(fuel*60))
    lay = dict(fuel=fuel, ship=[round(sx), round(sy)], v0=[round(v[0]), round(v[1])], planets=[dict(cls=cp, p=[round(pp[0]), round(pp[1])])],
               G=None, star=None, turret=[], rescue=[])
    a = int(rng.integers(AMIN, 50)); n = int(rng.integers(nf//3, nf + 1))
    ga = rng.uniform(0, 2*np.pi); dg = rng.uniform(bp + 90, bp + 240); gp = pp + dg*np.array([np.cos(ga), np.sin(ga)])
    if not (40 < gp[0] < 1110 and 40 < gp[1] < 608) or np.hypot(*(gp - [sx, sy])) < 90: return None
    lay['turret'] = [dict(p=[round(gp[0]), round(gp[1])], kind='gun', aim=round(float(np.degrees(ga + np.pi)), 1), reach=round(dg - bp, 1),
                          period=PER, phase=round(float(rng.integers(0, PER))/60, 4), target=0, up=True)]
    lw = dict(lay, planets=[dict(lay['planets'][0], item='gravity_up')])
    o = S.run(lw, [a], [a + n], L=0, maxf=MAXF, trace=True)
    P = np.array(o['tr'])[:, :2, 0]; end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(P); end = min(end, len(P))
    if end < 80: return None
    dd = np.hypot(P[:end, 0] - pp[0], P[:end, 1] - pp[1]); jc = int(dd.argmin())
    if jc < 20 or jc + 40 >= end: return None
    # FRB 행성: 기준 길 한 점 옆(파면이 길에 닿는 거리)
    cf = int(rng.choice([0, 1])); bf, Rf = S.PLANET[cf][:2]
    jf = int(rng.integers(5, min(jc + 120, end - 2)))
    q = P[jf]; tv = P[jf + 1] - P[jf - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
    fp = q + nv*rng.choice([-1, 1])*float(rng.uniform(bf + 40, Rf - 30))
    if not (70 < fp[0] < 1080 and 70 < fp[1] < 578) or np.hypot(*(fp - pp)) < bp + bf + 150 or np.hypot(*(fp - [sx, sy])) < bf + 60: return None
    if np.hypot(*(fp - gp)) < bf + 50: return None
    lay['planets'].append(dict(cls=cf, p=[round(fp[0]), round(fp[1])], ab='frb', phase=round(float(rng.integers(0, 180))/60, 4)))
    # 봉인탄 포대: 기준 길 한 점을 가로지름
    j0 = max(5, a - 30); j1 = min(a + n + 30, end - 2)
    if j1 <= j0 + 1: return None
    js = int(rng.integers(j0, j1))
    q = P[js]; tv = P[js + 1] - P[js - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
    if rng.random() < float(os.environ.get('HEAD', 0.5)):  # 마주 오는 얕은 각
        ang = np.arctan2(-tv[1], -tv[0]) + rng.choice([-1, 1])*rng.uniform(0.15, 0.45)
    else:
        sd = nv*rng.choice([-1, 1]); ang = np.arctan2(sd[1], sd[0]) + rng.uniform(-0.6, 0.6)
    sd = np.array([np.cos(ang), np.sin(ang)])
    fd = float(rng.uniform(90, 220)); tp = q - sd*fd
    if not (40 < tp[0] < 1110 and 40 < tp[1] < 608) or any(np.hypot(*(tp - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']) or np.hypot(*(tp - gp)) < 60: return None
    sper = int(rng.choice([180, 360]))
    lay['turret'].append(dict(p=[round(tp[0]), round(tp[1])], kind='shell', aim=round(float(np.degrees(ang)), 1), reach=round(fd + float(rng.uniform(50, 150)), 1),
                              period=sper, phase=round(float(rng.integers(0, sper))/60, 4)))
    if not seg_clear(gp, pp - (pp - gp)/dg*bp, lay['planets'][1:], margin=12): return None
    for L in range(0, PER, 15):  # 방치는 모든 출발 프레임에서 실패해야
        if int(S.run(lay, [0], [0], L=L, maxf=L + 1800)['res'][0]) in (0, 1): RS['idle'] += 1; return None
    # 구조 캡슐: 기준 길(L0 출발) jr 프레임 자리 옆 OFF에서 행성 M 표면으로 표류
    L0 = int(rng.integers(0, PER)); jr = int(rng.integers(max(a, 5), min(jc + 60, end - 2)))
    q = P[jr]; tv = P[jr + 1] - P[jr - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
    qc = q + nv*rng.choice([-1, 1])*float(rng.uniform(10, 50))
    dv = pp - qc; dist = float(np.hypot(*dv))
    if dist < bp + 30: return None
    dv = dv/dist; dt = S.RESCUE_SPEED*(L0 + jr)/60.0; cp0 = qc - dv*dt
    if not (40 < cp0[0] < 1110 and 40 < cp0[1] < 608): return None
    if any(np.hypot(*(cp0 - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 30 for p in lay['planets']): return None
    lay['rescue'] = [dict(p=[round(float(cp0[0]), 1), round(float(cp0[1]), 1)], ang=round(float(np.degrees(np.arctan2(dv[1], dv[0]))), 1),
                          len=round(dist + dt - bp, 1))]
    return lay


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time()
    while time.time() - t0 < secs:
        lay = gen(rng)
        if lay is None: continue
        cs = score(lay)
        if cs: print(cs, json.dumps(lay), flush=True)
    print('n', DBG, RS, 'time', round(time.time() - t0, 1))
