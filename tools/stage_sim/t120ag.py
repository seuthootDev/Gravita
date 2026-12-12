# T120a Stage 76 배치 생성(sim31, t119dg 틀): 우주선이 자기장 행성(spin s)을 스치며 한쪽으로 꺾이고(판단 ② 밀기 시작 A),
#  그 뒤 설치탄이 기준 길 위에 놓는 자기장 영역(반대 spin −s, 240f)을 켜진 동안 지나야 반대로 꺾여(S자) Goal 쪽(판단 ① 출발 L).
#  길 옆 행성 M(일반)이 길이 N을 가른다(판단 ③). 지름길 없음(입문).
#  칸 조건: 방치(모든 L)·꾹(A 0)·톡 WIN 0, 출발 창 60~WMAXR×PER, 설치 무효 WIN ≤ 1−DDIF, |자기장 행성 능력 무효 −1| ≥ MDIF,
#   |행성 M 중력 끔 −1| ≥ ODIF, 중력 끔 ≤ 25%, 폭 NWID, 런 길이 ≥ RUNW, 85%가 FASTF 안.
#  사용: python t120ag.py <seed> <초>   → 줄마다 [EXACT ...] + 배치 json
import os, sys, json, time, numpy as np
import sim31 as S
from t111g import circ, bands, seg_clear
from t116ag import C, NX, NY, DISK, GR
PERS = [int(x) for x in os.environ.get('PER', '480').split(',')]
STEPL = int(os.environ.get('STEPL', 10))
AST = int(os.environ.get('AST', 4)); AMAX = int(os.environ.get('AMAX', 100)); As = np.arange(0, AMAX + 1, AST)
AMIN = int(os.environ.get('AMIN', 6)); CLEAR = float(os.environ.get('CLEAR', 20)); MAXF = int(os.environ.get('MAXF', 900))
NST = int(os.environ.get('NST', 3)); NB = int(os.environ.get('NB', 2)); WLMAX = int(os.environ.get('WLMAX', 260))
DDIF = float(os.environ.get('DDIF', 0.5)); MDIF = float(os.environ.get('MDIF', 0.3)); ODIF = float(os.environ.get('ODIF', 0.3))
MINW = int(os.environ.get('MINW', 60)); WMAXR = float(os.environ.get('WMAXR', 0.6))
HOLDR = float(os.environ.get('HOLDR', 0.1)); HOLDA = float(os.environ.get('HOLDA', 0.25)); NWID = float(os.environ.get('NWID', 1.8))
ZGAP = float(os.environ.get('ZGAP', 30)); FUW = int(os.environ.get('FUW', 20)); AFR = float(os.environ.get('AFR', 0.55)); RUNW = float(os.environ.get('RUNW', 5)); RFR = float(os.environ.get('RFR', 0.3))
XMAXF = int(os.environ.get('XMAXF', 1500)); FASTF = int(os.environ.get('FASTF', 480)); FASTR = float(os.environ.get('FASTR', 0.85))
DBG = dict(n=0, c=0, w=0, wid=0, d=0, m=0, o=0, f=0, out=0, ex=0)
RS = dict(pos=0, pl=0, tu=0, sh=0, mg=0, band=0, amin=0, wid=0, idle=0)
Ls = None


def runlen(W):
    X = W.reshape(-1, W.shape[-1]).astype(np.int8); X = X[X.any(1)]
    if not len(X): return 0.0
    d = np.diff(np.pad(X, ((0, 0), (1, 1))), axis=1)
    return float(X.sum()/max((d == 1).sum(), 1))


def grid(nf):
    Ns = np.unique(np.r_[0, 2, np.arange(0, nf + 1, NST), nf])
    AA, NN = np.meshgrid(As, Ns, indexing='ij')
    return Ns, AA.ravel(), NN.ravel()


def dep_off(lay): return dict(lay, turret=[dict(t, item='ability_off') if t['kind'] == 'deploy' else t for t in lay['turret']])
def mag_off(lay): return dict(lay, planets=[dict(p, item='ability_off') if p.get('ab') == 'mag' else p for p in lay['planets']])
def pm_off(lay): return dict(lay, planets=[dict(p, item='gravity_off') if not p.get('ab') else p for p in lay['planets']])


def cover(lay, AA, NN, clear=False, **kw):
    out = []
    for L in Ls:
        o = S.run(dict(lay, G=None, star=None), AA + L, AA + NN + L, L=int(L), maxf=int(L) + MAXF, trace=True, **kw)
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
    W = np.zeros((len(Ls), len(AA)), bool); F = np.zeros_like(W)
    for i, L in enumerate(Ls):
        o = S.run(dict(lay, G=list(G), star=None), AA + L, AA + NN + L, L=int(L), maxf=int(L) + XMAXF, **kw)
        W[i] = o['res'] == 1; F[i] = W[i] & (o['fr'] - L <= FASTF)
    exact.F = F
    return W


def score(lay):
    global Ls
    PER = lay['turret'][0]['period']; Ls = np.arange(0, PER, STEPL)
    DBG['n'] += 1
    nf = int(round(lay['fuel']*60)); Ns, AA, NN = grid(nf); sh = (len(Ls), len(As), len(Ns)); K = len(Ls)*len(AA)
    M = cover(lay, AA, NN, clear=True).reshape(*sh, -1); M0 = cover(lay, AA, NN).reshape(*sh, -1)
    bad0 = M0[:, :, 0].any((0, 1)) | M0[:, :, 1].any((0, 1))
    cand = M.any((0, 1, 2)) & ~bad0
    nm_ = M.reshape(K, -1).sum(0)
    hA = M[:, :, -1].sum((0, 1))/np.maximum(M.any(2).sum((0, 1)), 1); cand &= hA <= 1.0
    if not cand.any(): return []
    DBG['c'] += 1
    cLc = M.sum((1, 2)); win = cLc >= RFR*cLc.max(0, keepdims=True); win &= cLc > 0
    wl = np.array([circ(win[:, c]) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    cand &= (wl >= 60) & (wl <= min(WLMAX, WMAXR*PER))
    if not cand.any(): return []
    DBG['w'] += 1
    for c in np.where(cand)[0]:
        if M[..., c].sum()/max(M[..., c].any(2).sum(), 1) < NWID: cand[c] = False
    if not cand.any(): return []
    DBG['wid'] += 1
    nd = cover(dep_off(lay), AA, NN).reshape(K, -1).sum(0)
    cand &= (nd/np.maximum(nm_, 1) - 1 <= -DDIF)
    if not cand.any(): return []
    DBG['d'] += 1
    nmg = cover(mag_off(lay), AA, NN).reshape(K, -1).sum(0)
    cand &= np.abs(nmg/np.maximum(nm_, 1) - 1) >= MDIF
    if not cand.any(): return []
    DBG['m'] += 1
    npm = cover(pm_off(lay), AA, NN).reshape(K, -1).sum(0)
    cand &= np.abs(npm/np.maximum(nm_, 1) - 1) >= ODIF
    if not cand.any(): return []
    DBG['o'] += 1
    Mg = cover(lay, AA, NN, grav=False).reshape(K, -1).sum(0)
    dp = np.asarray(lay['turret'][0]['p']) + lay['turret'][0]['reach']*np.array([np.cos(np.radians(lay['turret'][0]['aim'])), np.sin(np.radians(lay['turret'][0]['aim']))])
    out = []
    for c in np.where(cand)[0]:
        x, y = (c % NX)*C + 12, (c//NX)*C + 12
        if not (50 < x < 1100 and 50 < y < 600) or (x < 380 and y < 140): RS['pos'] += 1; continue
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']) or np.hypot(x - dp[0], y - dp[1]) < lay['turret'][0]['dep']['r'] + 30: RS['pl'] += 1; continue
        if any(np.hypot(x - t['p'][0], y - t['p'][1]) < 70 for t in lay['turret']): RS['tu'] += 1; continue
        if np.hypot(x - lay['ship'][0], y - lay['ship'][1]) < 180: RS['sh'] += 1; continue
        if Mg[c] > 0.25*nm_[c]: RS['mg'] += 1; continue
        b = bands(As[M[..., c].any((0, 2))], AST)
        if len(b) > NB: RS['band'] += 1; continue
        if b[0][0] < AMIN: RS['amin'] += 1; continue
        if M[..., c].any((0, 2)).mean() > AFR: RS['afr'] = RS.get('afr', 0) + 1; continue
        r = lambda v: v/max(nm_[c], 1)
        out.append((float(min(wl[c], 150)/3 + (1 - r(nd[c]))*20 + min(abs(r(nmg[c]) - 1), 1.5)*15 + min(abs(r(npm[c]) - 1), 1)*10), x, y))
    out.sort(key=lambda r_: -r_[0]); out = out[:int(os.environ.get('TOPK', 3))]
    if not out: return []
    DBG['out'] += 1
    Ns = np.arange(0, nf + 1); AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel(); sh = (len(Ls), len(As), len(Ns))
    ex = []
    for _, gx, gy in out:
        W = exact(lay, (gx, gy), AA, NN).reshape(sh)
        base = int(W.sum()); fr_ = exact.F.sum()/max(base, 1)
        if fr_ < FASTR: continue
        if base < MINW or W[:, :, :3].any(): continue
        cL = W.sum((1, 2)); w0 = circ(cL >= RFR*cL.max())*STEPL
        if w0 < 60 or circ(W.any((1, 2)))*STEPL > WMAXR*PER: continue
        dd = {}
        for nm, fn in (('dep', dep_off), ('mag', mag_off), ('pm', pm_off)):
            dd[nm] = round(float(exact(fn(lay), (gx, gy), AA, NN).sum()/base), 2)
        Wa = exact(lay, (gx, gy), AA, NN, ally=True)
        if os.environ.get('DEB'): print(' ex', gx, gy, w0, base, dd, flush=True)
        if dd['dep'] - 1 > -DDIF or abs(dd['mag'] - 1) < MDIF or abs(dd['pm'] - 1) < ODIF: continue
        DBG['ex'] += 1
        best = None
        for nf2 in range(nf, max(nf//3, 8), -1):  # 연료를 뒤에서 고름: 이기는 N이 연료의 70~95%에 오도록
            Wc = W[:, :, :nf2 + 1]; b2 = int(Wc.sum())
            if b2 < MINW or Wc[:, 0, nf2].any() or Wc[:, :, nf2].sum() > HOLDR*b2: continue
            fu = int(Wc[:, :, int(np.ceil(0.7*nf2)):int(np.floor(0.95*nf2)) + 1].sum())
            if best is None or fu > best[0]: best = (fu, nf2)
        if best is None or best[0] < FUW: continue
        fu, nf2 = best; W = W[:, :, :nf2 + 1]; Ns2 = Ns[:nf2 + 1]; sh2 = W.shape; base = int(W.sum())
        ab = bands(As[W.any((0, 2))], AST)
        if ab[0][0] < AMIN: continue
        if W.any((0, 2)).mean() > AFR: continue
        rl = runlen(W)
        if rl < RUNW: continue
        cL = W.sum((1, 2)); w0 = circ(cL >= RFR*cL.max())*STEPL
        if w0 < 60: continue
        NNg = np.broadcast_to(Ns2, sh2)
        ex.append(('EXACT', round(nf2/60, 4), PER, w0, base, dd, 'ally', int(Wa.sum()), 'hold', int(W[:, :, -1].sum()),
                   'run', round(rl, 1), 'fu', fu, 'fu_r', round(fu/base, 2), 'Nm', round(float(NNg[W].mean()), 1),
                   ab, bands(Ns2[W.any((0, 1))], 1), gx, gy))
    return ex


def path_of(lay, a, n):
    o = S.run(lay, [a], [a + n], L=0, maxf=MAXF, trace=True)
    P = np.array(o['tr'])[:, :2, 0]; end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(P)
    return P, min(end, len(P))


def gen(rng):
    cm = int(rng.choice([0, 1])); bp, Rp = S.PLANET[cm][:2]
    pp = rng.uniform([300, 160], [850, 490])
    th = rng.uniform(0, 2*np.pi); r0 = rng.uniform(bp + 140, bp + 300)
    sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)])
    if not (60 < sx < 1090 and 60 < sy < 590): return None
    imp = rng.uniform(bp + 30, bp + 120)*rng.choice([-1, 1]); spd = rng.uniform(float(os.environ.get('V0', 140)), float(os.environ.get('V1', 280)))
    to = (pp - np.array([sx, sy]))/r0; nrm = np.array([-to[1], to[0]])
    aim = pp + nrm*imp - np.array([sx, sy]); v = aim/np.hypot(*aim)*spd
    fuel = float(rng.choice([0.75, 1.0])); nf = int(round(fuel*60)); spin = int(rng.choice([-1, 1]))
    lay = dict(fuel=fuel, ship=[round(sx), round(sy)], v0=[round(v[0]), round(v[1])],
               planets=[dict(cls=cm, p=[round(pp[0]), round(pp[1])], ab='mag', spin=spin)],
               G=None, star=None, turret=[], rescue=[], bh=[], bh_item=[])
    a = int(rng.integers(AMIN, 40)); n = int(rng.integers(nf//3, nf + 1))
    P, end = path_of(lay, a, n)
    if end < 80: return None
    dd = np.hypot(P[:end, 0] - pp[0], P[:end, 1] - pp[1]); jc = int(dd.argmin())
    if jc < 10 or jc + 60 >= end: return None
    # 설치 자기장: 자기장 행성 뒤 기준 길 위 한 점, 영역이 행성 영역과 안 겹침
    r = float(rng.uniform(60, 110)); zp = bp + S.MAG_MARGIN
    js = [j for j in range(jc + 10, min(jc + 160, end - 2)) if np.hypot(*(P[j] - pp)) > zp + r + 10]
    if not js: return None
    jd = int(rng.choice(js[:60]))
    tv = P[jd + 1] - P[jd - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
    q = P[jd] + nv*rng.uniform(-0.6, 0.6)*r
    if not (r + 20 < q[0] < 1152 - r - 20 and r + 20 < q[1] < 648 - r - 20): return None
    if np.hypot(*(q - pp)) < zp + r + ZGAP: return None  # 두 자기장 영역 사이 틈(설치 테두리 반경 + 14도 안 닿게)
    sd = nv*rng.choice([-1, 1]); ang = np.arctan2(sd[1], sd[0]) + rng.uniform(-0.6, 0.6)
    dvec = np.array([np.cos(ang), np.sin(ang)]); reach = float(rng.uniform(r + 60, r + 220)); tp = q - dvec*reach
    if not (40 < tp[0] < 1110 and 40 < tp[1] < 608) or np.hypot(*(tp - pp)) < bp + 70 or np.hypot(*(tp - [sx, sy])) < 90: return None
    per = int(rng.choice(PERS))
    lay['turret'] = [dict(p=[round(tp[0]), round(tp[1])], kind='deploy', aim=round(float(np.degrees(ang)), 1), reach=round(reach, 1),
                          period=per, phase=round(float(rng.integers(0, per))/60, 4), dep=dict(kind='mag', r=round(r), spin=-spin))]
    # 기준 길을 설치 자기장 켬으로 다시(늘 켜진 것처럼: 테스트용 period 큰 값 대신 지자기 줄)
    lon = dict(lay, turret=[], geo=[dict(p=[float(q[0]), float(q[1])], r=r, flip=1e6, phase=0.0 if -spin > 0 else 1e6)])
    try:
        P2, end2 = path_of(lon, a, n)
    except Exception:
        P2, end2 = P, end
    if end2 < jd + 40: return None
    # 행성 M: 설치 자기장 뒤 길 옆
    jb = int(rng.integers(jd + 15, min(jd + 150, end2 - 2))) if jd + 15 < end2 - 2 else None
    if jb is None: return None
    tv = P2[jb + 1] - P2[jb - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
    pc = int(rng.choice([0, 1, 2])); pb = S.PLANET[pc][0]
    pm = P2[jb] + nv*rng.choice([-1, 1])*float(rng.uniform(pb + 60, pb + 200))
    if not (pb + 30 < pm[0] < 1152 - pb - 30 and pb + 30 < pm[1] < 648 - pb - 30): return None
    if np.hypot(*(pm - pp)) < bp + pb + 120 or np.hypot(*(pm - q)) < r + pb + 30 or np.hypot(*(pm - tp)) < pb + 60 or np.hypot(*(pm - [sx, sy])) < pb + 80: return None
    lay['planets'].append(dict(cls=pc, p=[round(pm[0]), round(pm[1])]))
    for L in range(0, per, 20):  # 방치는 모든 출발 프레임에서 실패해야
        if int(S.run(lay, [0], [0], L=L, maxf=L + 1800)['res'][0]) in (0, 1): RS['idle'] += 1; return None
    return lay


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time()
    while time.time() - t0 < secs:
        lay = gen(rng)
        if lay is None: continue
        cs = score(lay)
        if cs: print(cs, json.dumps(lay), flush=True)
    print('n', DBG, RS, 'time', round(time.time() - t0, 1))
