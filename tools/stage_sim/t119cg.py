# T119c Stage 73 배치 생성(sim30, t119bg 틀): 우주선이 화염 행성 곁(열 영역)을 지나감. 중력건(약화 ×0.5, 주기 PER, 효과 180f)이
#  화염 행성을 쏨 → 약화된 3초 안에 지나야 덜 끌려 열 영역을 빨리 빠져나감(판단 ① 출발 = 건 박자). 밀기 시작이 열 게이지를 정함(판단 ②), 길이(③).
#  길 뒤쪽 행성 M이 Goal로 꺾음. 구조 캡슐은 기준 길 옆을 지나 화염 행성 표면으로 표류(선택).
#  칸 조건: 방치·꾹(A 0)·톡 WIN 0, 출발 창 ≥ 60, 건 무효 WIN ≤ 1−LDIF, 화염 무효 WIN ≥ FMUL배(지름길), 행성 M 끔 ≥ MDIF 달라짐, 중력 끔 ≤ 25%, 구조 ≥ MINR.
#  사용: python t119cg.py <seed> <초>   → 줄마다 [EXACT ...] + 배치 json
import os, sys, json, time, numpy as np
import sim30 as S
from t111g import circ, bands, seg_clear
from t116ag import C, NX, NY, DISK, GR
PER = int(os.environ.get('PER', 360))
STEPL = int(os.environ.get('STEPL', 10)); Ls = np.arange(0, PER, STEPL)
AST = int(os.environ.get('AST', 4)); AMAX = int(os.environ.get('AMAX', 120)); As = np.arange(0, AMAX + 1, AST)
AMIN = int(os.environ.get('AMIN', 10)); CLEAR = float(os.environ.get('CLEAR', 20)); MAXF = int(os.environ.get('MAXF', 900))
NST = int(os.environ.get('NST', 3)); NB = int(os.environ.get('NB', 2)); WLMAX = int(os.environ.get('WLMAX', 200))
LDIF = float(os.environ.get('LDIF', 0.3)); FDIF = float(os.environ.get('FDIF', 0.3)); MINW = int(os.environ.get('MINW', 60)); WMAXR = float(os.environ.get('WMAXR', 0.6))
OFF0 = float(os.environ.get('OFF0', 10)); OFF1 = float(os.environ.get('OFF1', 60)); MINR = int(os.environ.get('MINR', 5)); HOLDR = float(os.environ.get('HOLDR', 0.1)); HOLDA = float(os.environ.get('HOLDA', 0.25))
FMUL = float(os.environ.get('FMUL', 2.0)); MDIF = float(os.environ.get('MDIF', 0.3)); NWID = float(os.environ.get('NWID', 2.5))
VLO = float(os.environ.get('VLO', 0.6)); VHI = float(os.environ.get('VHI', 1.15))
DBG = dict(n=0, c=0, w=0, l=0, f=0, o=0, ex=0)
RS = dict(pos=0, pl=0, tu=0, sh=0, mg=0, band=0, amin=0)


def grid(nf):
    Ns = np.unique(np.r_[0, 2, np.arange(0, nf + 1, NST), nf])
    AA, NN = np.meshgrid(As, Ns, indexing='ij')
    return Ns, AA.ravel(), NN.ravel()


def off(lay, key, cond):
    return dict(lay, **{key: [dict(t, item='ability_off') if cond(t) else t for t in lay[key]]})


def laser_off(lay): return off(lay, 'turret', lambda t: t['kind'] == 'gun')
def frost_off(lay): return off(lay, 'planets', lambda p: p.get('ab') == 'fire')
def m_off(lay): return dict(lay, planets=[dict(p, item='gravity_off') if i == 1 else p for i, p in enumerate(lay['planets'])])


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
    hA = M[:, :, -1].sum((0, 1))/np.maximum(M.any(2).sum((0, 1)), 1); cand &= hA <= HOLDA + 0.1
    if not cand.any(): return []
    DBG['c'] += 1
    win = M.any((1, 2)); wl = np.array([circ(win[:, c]) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    cand &= (wl >= 60) & (wl <= WLMAX)
    if not cand.any(): return []
    DBG['w'] += 1
    Ml = cover(laser_off(lay), AA, NN).reshape(*sh, -1)
    wll = np.array([circ(Ml[..., c].any((1, 2))) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    nl = Ml.reshape(len(Ls)*len(AA), -1).sum(0)
    cand &= (nl/np.maximum(nm_, 1) - 1 <= -LDIF)
    if not cand.any(): return []
    DBG['l'] += 1
    Mf = cover(frost_off(lay), AA, NN, clear=True).reshape(len(Ls)*len(AA), -1).sum(0)
    cand &= Mf/np.maximum(nm_, 1) >= FMUL
    if not cand.any(): return []
    Mm = cover(m_off(lay), AA, NN).reshape(len(Ls)*len(AA), -1).sum(0)
    cand &= np.abs(Mm/np.maximum(nm_, 1) - 1) >= MDIF
    if not cand.any(): return []
    DBG['f'] += 1
    Mg = cover(lay, AA, NN, grav=False).reshape(len(Ls)*len(AA), -1).sum(0)
    out = []
    for c in np.where(cand)[0]:
        x, y = (c % NX)*C + 12, (c//NX)*C + 12
        if not (70 < x < 1080 and 70 < y < 580) or (x < 380 and y < 140): RS['pos'] += 1; continue
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']): RS['pl'] += 1; continue
        if any(np.hypot(x - t['p'][0], y - t['p'][1]) < 70 for t in lay['turret']): RS['tu'] += 1; continue
        if np.hypot(x - lay['ship'][0], y - lay['ship'][1]) < 180: RS['sh'] += 1; continue
        if Mg[c] > 0.25*nm_[c]: RS['mg'] += 1; continue
        if M[..., c].sum()/max(M[..., c].any(2).sum(), 1) < NWID: RS['wid'] = RS.get('wid', 0) + 1; continue
        b = bands(As[M[..., c].any((0, 2))], AST)
        if len(b) > NB: RS['band'] += 1; continue
        if b[0][0] < AMIN: RS['amin'] += 1; continue
        out.append((float(min(wl[c], 150)/3 + min(Mf[c]/max(nm_[c], 1), 4)*8 + min(abs(nl[c]/max(nm_[c], 1) - 1), 1.5)*20), x, y))
    out.sort(key=lambda r: -r[0]); out = out[:4]
    if not out: return []
    DBG['o'] += 1
    ex = []
    for _, gx, gy in out:
        W, R = exact(lay, (gx, gy), AA, NN); W = W.reshape(sh); R = R.reshape(sh)
        base = int(W.sum())
        if base < MINW or W[:, :, 0].any() or W[:, 0, -1].any() or W[:, :, 1].any(): continue
        w0 = circ(W.any((1, 2)))*STEPL
        if w0 < 60 or w0 > WMAXR*PER: continue
        Wl, _ = exact(laser_off(lay), (gx, gy), AA, NN); Wf, _ = exact(frost_off(lay), (gx, gy), AA, NN); Wm, _ = exact(m_off(lay), (gx, gy), AA, NN); md = Wm.sum()/base - 1
        wl_ = circ(Wl.reshape(sh).any((1, 2)))*STEPL; ld = Wl.sum()/base - 1; fd = Wf.sum()/base - 1
        NNg = np.broadcast_to(Ns, sh); la = W.any(2); hla = W[:, :, -1]
        if os.environ.get('DEB'): print(' ex', gx, gy, w0, base, wl_, round(float(ld), 2), round(float(fd), 2), round(float(md), 2), int(R.sum()), 'hold', int(hla.sum()), round(float(hla.sum()/max(la.sum(), 1)), 2), json.dumps(lay) if os.environ.get('DEB') == '2' else '', flush=True)
        if ld > -LDIF or fd + 1 < FMUL or abs(md) < MDIF: continue
        nr = int(R.sum()); nwr = int((W & ~R).sum())
        if nwr < MINW or nr < MINR: continue
        DBG['ex'] += 1
        ab = bands(As[W.any((0, 2))], AST)
        if ab[0][0] < AMIN: continue
        NNg = np.broadcast_to(Ns, sh); hold = int(W[:, :, -1].sum()); nhi = int(NNg[W].max())
        if hold > HOLDR*base or base/max(W.any(2).sum(), 1) < NWID: continue
        la = W.any(2); hla = W[:, :, -1]
        if hla.sum() > HOLDA*la.sum(): continue
        nr_m = float(NNg[R].mean()) if nr else 0.0; nw_m = float(NNg[W & ~R].mean())
        ex.append(('EXACT', lay['fuel'], w0, base, wl_, round(float(ld), 2), round(float(fd), 2), round(float(md), 2), 'resc', nr, nwr, 'hold', hold, 'holdA', round(float(hla.sum()/max(la.sum(), 1)), 2), 'nhi', nhi, 'Nm', round(nw_m, 1), round(nr_m, 1),
                   bands(As[W.any((0, 2))], AST), bands(Ns[W.any((0, 1))], NST), gx, gy))
    return ex


def gen(rng):
    cf = int(rng.choice([1, 2])); bf, Rf, st = S.PLANET[cf][:3]
    pp = rng.uniform([330, 180], [820, 470])
    th = rng.uniform(0, 2*np.pi); r0 = rng.uniform(bf + 30, bf + S.HEAT_MARGIN - 5)
    sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)])
    if not (60 < sx < 1090 and 60 < sy < 590): return None
    vc = np.sqrt(st/r0); spd = vc*rng.uniform(VLO, VHI); dirn = rng.choice([-1, 1]); tilt = rng.uniform(-0.4, 0.4)
    t = np.array([-np.sin(th), np.cos(th)])*dirn; rad = np.array([np.cos(th), np.sin(th)])
    v = (t*np.cos(tilt) + rad*np.sin(tilt))*spd
    fuel = float(rng.choice([0.75, 1.0])); nf = int(round(fuel*60))
    lay = dict(fuel=fuel, ship=[round(sx), round(sy)], v0=[round(v[0]), round(v[1])], planets=[dict(cls=cf, p=[round(pp[0]), round(pp[1])], ab='fire')],
               G=None, star=None, turret=[], rescue=[])
    a = int(rng.integers(AMIN, 60)); n = int(rng.choice([nf, nf*2//3]))
    ga = rng.uniform(0, 2*np.pi); dg = rng.uniform(bf + 90, bf + 260); gp = pp + dg*np.array([np.cos(ga), np.sin(ga)])
    if not (40 < gp[0] < 1110 and 40 < gp[1] < 608) or np.hypot(*(gp - [sx, sy])) < 90: return None
    lay['turret'] = [dict(p=[round(gp[0]), round(gp[1])], kind='gun', aim=round(float(np.degrees(ga + np.pi)), 1), reach=round(dg - bf, 1),
                          period=PER, phase=round(float(rng.integers(0, PER))/60, 4), target=0, up=False)]
    # 약화된 채(아이템 약화)로 기준 길을 그려 행성 M 자리를 정함
    lw = dict(lay, planets=[dict(lay['planets'][0], item='gravity_down')])

    def path(l):
        o = S.run(l, [a], [a + n], L=0, maxf=MAXF, trace=True)
        P = np.array(o['tr'])[:, :2, 0]; end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(P)
        return P, min(end, len(P))
    P, end = path(lw)
    dd = np.hypot(P[:end, 0] - pp[0], P[:end, 1] - pp[1])
    if end < 60: return None
    ins = np.where(dd < bf + S.HEAT_MARGIN)[0]
    jc = int(ins.max()) if len(ins) else 0  # 열 영역을 마지막으로 나오는 프레임
    jf = int(rng.integers(jc + 15, jc + 140))
    if jf + 2 >= end: return None
    q = P[jf]; tv = P[jf + 1] - P[jf - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
    mc = int(rng.choice([0, 1])); bm = S.PLANET[mc][0]
    mp = q + nv*rng.choice([-1, 1])*(bm + float(rng.uniform(40, 150)))
    if not (80 < mp[0] < 1070 and 80 < mp[1] < 570) or np.hypot(*(mp - pp)) < bf + bm + 140: return None
    if np.hypot(*(mp - gp)) < bm + 60 or np.hypot(*(mp - [sx, sy])) < bm + 80: return None
    lay['planets'].append(dict(cls=mc, p=[round(mp[0]), round(mp[1])]))
    if not seg_clear(gp, pp - (pp - gp)/dg*bf, lay['planets'][1:], margin=12): return None
    for L in range(0, PER, 15):  # 방치는 모든 출발 프레임에서 실패해야
        if int(S.run(lay, [0], [0], L=L, maxf=L + 1800)['res'][0]) in (0, 1): RS['idle'] = RS.get('idle', 0) + 1; return None
    # 구조 캡슐: 기준 길(L0 출발) jr 프레임 자리에서 옆으로 OFF 떨어진 점을 그 절대 프레임에 지나 화염 행성 표면으로 표류
    if min(jc + 20, end - 2) <= max(a, 5) + 1: return None
    L0 = int(rng.integers(0, PER)); jr = int(rng.integers(max(a, 5), min(jc + 20, end - 2)))
    if jr + 2 >= end: return None
    q = P[jr]; tv = P[jr + 1] - P[jr - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
    qc = q + nv*rng.choice([-1, 1])*float(rng.uniform(OFF0, OFF1))
    dv = pp - qc; dist = float(np.hypot(*dv))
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
    print('n', DBG, RS, 'time', round(time.time() - t0, 1))
