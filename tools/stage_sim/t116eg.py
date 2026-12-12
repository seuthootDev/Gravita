# T116e Stage 70 퍼즐 배치 생성(sim29, t116dg 틀): 행성 M 영향권 안 출발 → 밀기 1(A1, N1)로 탱크를 비움 → 빙결탄 길이
#  캡슐 앞 길을 가로지름(맞으면 30f 멈춰 캡슐을 놓침) → 급유 캡슐(마주 옴) → 웜홀 입구 → 출구 → 밀기 2(A2 = 웜홀 출구 + 1, N2)
#  → 문(피날레 게이트) 칸. 레이저 빔이 출구 뒤 길을 가로지름. 급유선·빙결·레이저 주기 300(한 박자).
#  Goal 칸 조건: 탱크 안 입력(1차·탱크 안 두 번)은 안 닿음, 방치 실패, 출발 창 ≥ 60+GAIN, x ≥ GXMIN(피날레가 오른쪽).
#  정밀: 빙결 무효·레이저 무효 WIN 차이 ≥ SDIF·LDIF, 웜홀 끔 WIN ≤ WOFF배, 지름길(행성 제거·레이저 무효) 기록.
#  사용: python t116eg.py <seed> <초>
import os, sys, json, time, numpy as np
import sim29 as S
from t111g import circ, seg_clear
from t116bg import trace_xy, cells, C, NX, NY, GR
PER = 300
STEPL = int(os.environ.get('STEPL', 10)); Ls = np.arange(0, PER, STEPL)
AST = int(os.environ.get('AST', 4)); AMAX = int(os.environ.get('AMAX', 80)); As = np.arange(0, AMAX + 1, AST)
N2ST = int(os.environ.get('N2ST', 2)); CFMAX = int(os.environ.get('CFMAX', 150)); WMAX = int(os.environ.get('WMAX', 120)); MAXF = int(os.environ.get('MAXF', 900))
GAIN = int(os.environ.get('GAIN', 0)); SDIF = float(os.environ.get('SDIF', 0.15)); LDIF = float(os.environ.get('LDIF', 0.2)); WOFF = float(os.environ.get('WOFF', 0.2))
GXMIN = int(os.environ.get('GXMIN', 820)); N2W = float(os.environ.get('N2W', 4)); CEL = float(os.environ.get('CEL', 8)); HEAD = float(os.environ.get('HEAD', 0.8)); EXIN = int(os.environ.get('EXIN', 1)); CAPIN = int(os.environ.get('CAPIN', 1))
N1ST = int(os.environ.get('N1ST', 3)); NFS = [int(x) for x in os.environ.get('NFS', '30,45').split(',')]
DBG = dict(n=0, idle=0, cap=0, w=0, f=0, o=0)


def at_L(lay, L):
    sh = lambda ph, per: ((round(ph*60) + L) % per)/60.0
    return dict(lay, turret=[dict(t, phase=sh(t['phase'], t['period'])) for t in lay.get('turret', [])])


def run_L(lay, L, A, B, **kw):
    return S.run(at_L(lay, int(L)), A, B, L=0, maxf=MAXF, shift=int(L), **kw)


def kind_off(lay, kind):
    return dict(lay, turret=[dict(t, item='ability_off') if t['kind'] == kind else t for t in lay['turret']])


def planet_item(lay, it):
    return dict(lay, planets=[dict(p, item=it) if i == 0 else p for i, p in enumerate(lay['planets'])])


def warp_frames(X, Y):
    """프레임마다 위치가 40px 넘게 뛰면 웜홀. 반환 (첫 웜홀 프레임 또는 -1) 원소별"""
    if X.shape[0] < 2: return np.full(X.shape[1], -1)
    J = np.hypot(np.diff(X, axis=0), np.diff(Y, axis=0)) > 40
    return np.where(J.any(0), J.argmax(0) + 1, -1)


def two_pass(lay, L, AA, NN, n2max, worm_on=True):
    lL = dict(lay, G=None, star=None, fin=None)
    o1 = run_L(lL, L, AA, AA + NN, trace=True, worm_on=worm_on)
    X1, Y1, al1, Fu = trace_xy(o1)
    if X1 is None or X1.shape[0] < 2: return (None, None, None), None
    inc = np.diff(Fu, axis=0) > 1e-9
    has = inc.any(0); cf = np.where(has, inc.argmax(0) + 1, -1); has &= cf <= AA + NN + CFMAX
    wf = warp_frames(X1, Y1)
    if worm_on:
        has &= (wf > cf) & (wf <= cf + WMAX) & (wf < np.where(o1['fr'] > 0, o1['fr'], 10**6))
        A2b = wf + 1
    else:
        A2b = cf + 1 + 40
    idx = np.where(has)[0]
    N2s = np.arange(N2ST, n2max + 1, N2ST)
    if len(idx) == 0: return (X1, Y1, al1), None
    I = np.repeat(idx, len(N2s)); NN2 = np.tile(N2s, len(idx)); A2 = A2b[I]
    o2 = run_L(lL, L, AA[I], AA[I] + NN[I], A2=A2, B2=A2 + NN2, trace=True, worm_on=worm_on)
    X2, Y2, al2, _ = trace_xy(o2)
    return (X1, Y1, al1), (X2, Y2, al2, I, NN2, o2, NN[I])


def exact(lay, goals, nf, n2max, worm_on=True, fine=False):
    As_ = np.arange(0, AMAX + 1, 2) if fine else As
    AA, NN = np.meshgrid(As_, np.arange(1, nf + 1) if fine else np.unique(np.r_[np.arange(0, nf + 1, 3), nf]), indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    W2 = np.zeros((len(goals), len(Ls))); W1 = np.zeros((len(goals), len(Ls))); exact.wid = np.zeros(len(goals)); nI = np.zeros(len(goals)); nA = np.zeros(len(goals))
    for i, L in enumerate(Ls):
        p1, p2 = two_pass(lay, L, AA, NN, n2max, worm_on)
        X1, Y1, al1 = p1
        if X1 is not None:
            for g, (gx, gy) in enumerate(goals): W1[g, i] = (al1 & (np.hypot(X1 - gx, Y1 - gy) < GR)).any(0).sum()
        if p2 is None or p2[0] is None: continue
        X2, Y2, al2, I, NN2, o2, N1x = p2; over = N1x + NN2 > nf
        for g, (gx, gy) in enumerate(goals):
            h0 = (al2 & (np.hypot(X2 - gx, Y2 - gy) < GR)).any(0); W1[g, i] += (h0 & ~over).sum(); W2[g, i] = (h0 & over).sum()
            exact.wid[g] += (h0 & over).sum(); nI[g] += len(np.unique(I[h0 & over])); nA[g] += len(np.unique(AA[I[h0 & over]]))
    exact.cel = exact.wid/np.maximum(nA, 1)*N2ST; exact.wid = exact.wid/np.maximum(nI, 1)*N2ST
    return W2, W1


def score(lay):
    for L in Ls[::3]:
        o = run_L(lay, L, [0], [0])
        if int(o['res'][0]) in (0, 1): return []
    DBG['idle'] += 1
    big = dict(lay, fuel=4.0)
    nfm = max(NFS); N1s = np.arange(0, nfm + 1, N1ST); AA, NN = np.meshgrid(As, N1s, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    caps = np.round(np.array(NFS)*S.CAP_RATIO).astype(int); n2max = int(caps.max()) + nfm//2
    VAL = np.zeros((len(NFS), len(Ls), NX*NY), bool); INV = np.zeros((len(NFS), NX*NY), bool); ncap = 0
    for i, L in enumerate(Ls):
        p1, p2 = two_pass(big, L, AA, NN, n2max)
        if p1[0] is None: continue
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
    W = lay['worm']; best = []
    for j, nf in enumerate(NFS):
        cand = VAL[j].any(0) & ~INV[j]
        for c in np.where(cand)[0]:
            wl = circ(VAL[j, :, c])*STEPL
            if wl < 60 + GAIN: continue
            x, y = (c % NX)*C + C//2, (c//NX)*C + C//2
            if not (GXMIN < x < 1090 and 80 < y < 570): continue
            if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 80 for p in lay['planets']): continue
            if any(np.hypot(x - t['p'][0], y - t['p'][1]) < 80 for t in lay['turret']): continue
            if any(np.hypot(x - w['p'][0], y - w['p'][1]) < 90 for w in W): continue
            best.append((wl, int(nf), x, y))
    if not best: return []
    DBG['w'] += 1
    best.sort(key=lambda r: -r[0])
    pick = []
    for r in best:
        if all(np.hypot(r[2] - q[2], r[3] - q[3]) > 60 for q in pick): pick.append(r)
        if len(pick) == 3: break
    ex = []
    for (_, nf, gx, gy) in pick: ex += finish(dict(lay, fuel=round(nf/60, 4)), [(gx, gy)])
    if ex: DBG['o'] += 1
    return ex


def finish(lay, goals):
    nf = int(round(lay['fuel']*60)); n2max = int(round(nf*S.CAP_RATIO)) + 6
    W2, W1 = exact(lay, goals, nf, n2max)
    ex = []
    for g, (gx, gy) in enumerate(goals):
        base = W2[g].sum()
        if W1[g].sum() > 0 or base == 0: continue
        w0 = circ(W2[g] > 0)*STEPL
        if w0 < 60 + GAIN: continue
        wid = exact.wid[g]
        if wid < N2W:
            if os.environ.get('DEB'): print('  dbg wid', gx, gy, w0, int(base), round(float(wid), 1), flush=True)
            continue
        DBG['f'] += 1
        Wf, _ = exact(kind_off(lay, 'freeze'), [(gx, gy)], nf, n2max); fd = Wf.sum()/base - 1
        if abs(fd) < SDIF:
            if os.environ.get('DEB'): print('  dbg frz', gx, gy, w0, int(base), round(float(fd), 2), flush=True)
            continue
        Wl, _ = exact(kind_off(lay, 'laser'), [(gx, gy)], nf, n2max); ld = Wl.sum()/base - 1; lw = circ(Wl[0] > 0)*STEPL
        if abs(ld) < LDIF:
            if os.environ.get('DEB'): print('  dbg las', gx, gy, w0, int(base), round(float(fd), 2), round(float(ld), 2), flush=True)
            continue
        Ww, Ww1 = exact(lay, [(gx, gy)], nf, n2max, worm_on=False); wo = (Ww.sum() + Ww1.sum())/base
        if os.environ.get('DEB'): print('  dbg', gx, gy, 'w0', w0, int(base), 'frz', round(float(fd), 2), 'las', round(float(ld), 2), 'worm', round(float(wo), 2), flush=True)
        if wo > WOFF: continue
        _, Wq1 = exact(lay, [(gx, gy)], nf, n2max, fine=True)
        cel = float(exact.cel[0])
        if Wq1.sum() > 0 or cel < CEL:
            if os.environ.get('DEB'): print('  dbg fine one-push', gx, gy, int(Wq1.sum()), 'cel', round(cel, 1), flush=True)
            continue
        Wr, Wr1 = exact(planet_item(lay, 'gravity_off'), [(gx, gy)], nf, n2max); rr = (Wr.sum() + Wr1.sum())/base; rw = circ((Wr + Wr1)[0] > 0)*STEPL
        ex.append(('EXACT', lay['fuel'], w0, int(base), 'wid', round(float(wid), 1), 'cel', round(cel, 1), 'frz', round(float(fd), 2), 'las', round(float(ld), 2), lw, 'worm', round(float(wo), 2),
                   'rm', round(float(rr), 2), rw, gx, gy))
    return ex


def gen(rng):
    cp = 1; bp, Rp, st = S.PLANET[cp][:3]
    pp = rng.uniform([220, 160], [620, 480])
    r0 = rng.uniform(bp + 50, Rp*0.95); th = rng.uniform(0, 2*np.pi)
    sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)])
    if not (60 < sx < 900 and 60 < sy < 590) or (sx < 380 and sy < 140): return None
    vc = np.sqrt(st/r0); spd = vc*rng.uniform(0.7, 1.2); dirn = rng.choice([-1, 1]); tilt = rng.uniform(-0.5, 0.3)
    t = np.array([-np.sin(th), np.cos(th)])*dirn; rad = np.array([np.cos(th), np.sin(th)])
    v = (t*np.cos(tilt) + rad*np.sin(tilt))*spd
    fuel = float(rng.choice([n_/60 for n_ in NFS])); nf = int(round(fuel*60))
    lay = dict(fuel=fuel, ship=[round(sx), round(sy)], v0=[round(v[0]), round(v[1])], planets=[dict(cls=cp, p=[round(pp[0]), round(pp[1])])],
               G=None, star=None, turret=[], worm=[])
    a = int(rng.integers(4, 40)); n = nf

    def path(l, A2=None, B2=None):
        o = S.run(l, [a], [a + n], L=0, A2=A2, B2=B2, maxf=MAXF, trace=True)
        P = np.array([(t_[0][0], t_[1][0]) for t_ in o['tr']]); end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(P)
        return P, min(end, len(P)), o
    P, end, _ = path(lay)
    jc = a + n + int(rng.integers(10, 80))
    if jc + 2 >= end: return None
    q = P[jc]; tv = P[jc + 1] - P[jc - 1]; tv = tv/(np.hypot(*tv) + 1e-9)
    if not (80 < q[0] < 1070 and 80 < q[1] < 570): return None
    if CAPIN and np.hypot(*(q - pp)) > Rp*0.95: return None
    dev = np.pi + float(rng.uniform(-0.4, 0.4)) if rng.random() < HEAD else rng.choice([-1, 1])*float(rng.uniform(np.pi/4, np.pi/2))
    ang = np.arctan2(tv[1], tv[0]) + dev; bd = np.array([np.cos(ang), np.sin(ang)])
    d0 = float(rng.uniform(150, 380)); tp = q - bd*d0
    if not (30 < tp[0] < 1122 and 30 < tp[1] < 618): return None
    if np.hypot(*(tp - np.asarray(lay['ship']))) < 80: return None
    reach = d0 + float(rng.uniform(80, 240))
    g_hit = 30 + int(round((d0 - S.TU_BODY)/(S.CAP_SPEED/60)))
    lay['turret'].append(dict(p=[round(tp[0]), round(tp[1])], kind='tanker', aim=round(float(np.degrees(ang)), 1), reach=round(reach), period=PER,
                              phase=round(float((g_hit - jc) % PER)/60, 4)))
    P2, end2, o = path(lay)
    if int(o['cap_n'][0]) == 0: return None
    cfr = int(np.argmax(np.diff([t_[4][0] for t_ in o['tr']]) > 1e-9)) + 1
    # 웜홀 입구: 캡슐 뒤 길 위
    k = cfr + int(rng.integers(15, 70))
    if k + 2 >= end2: return None
    wi = P2[k]
    if not (90 < wi[0] < 1060 and 90 < wi[1] < 560): return None
    if np.hypot(*(wi - pp)) < bp + 60 or np.hypot(*(wi - np.asarray(lay['ship']))) < 120 or np.hypot(*(wi - tp)) < 60: return None
    if EXIN:
        rr = rng.uniform(bp + 50, Rp*0.9); tt = rng.uniform(0, 2*np.pi); wo = pp + rr*np.array([np.cos(tt), np.sin(tt)])
        if not (90 < wo[0] < 1060 and 90 < wo[1] < 560): return None
    else:
        wo = rng.uniform([150, 100], [1000, 550])
    if np.hypot(*(wo - wi)) < 250 or np.hypot(*(wo - pp)) < bp + 70 or np.hypot(*(wo - tp)) < 70: return None
    lay['worm'] = [dict(p=(round(wi[0]), round(wi[1])), partner=1, off=(0.0, 0.0)), dict(p=(round(wo[0]), round(wo[1])), partner=0, off=(0.0, 0.0))]
    P3, end3, o3 = path(lay)
    wf = warp_frames(P3[:, :1], P3[:, 1:2])[0]
    if wf < 0 or wf >= end3: return None
    n2 = int(round(nf*S.CAP_RATIO))
    P4, end4, o4 = path(lay, A2=[wf + 1], B2=[wf + 1 + n2])
    # 레이저: 출구 뒤 길(밀기 2 뒤)을 가로지름
    je = wf + int(rng.integers(8, 70))
    if je + 2 >= end4: return None
    q = P4[je]; tv = P4[je + 1] - P4[je - 1]; tv = tv/(np.hypot(*tv) + 1e-9)
    if not (60 < q[0] < 1090 and 60 < q[1] < 590): return None
    ang = np.arctan2(tv[1], tv[0]) + rng.choice([-1, 1])*float(rng.uniform(np.pi/4, np.pi/2)); bd = np.array([np.cos(ang), np.sin(ang)])
    d0 = float(rng.uniform(120, 380)); lp = q - bd*d0
    if not (30 < lp[0] < 1122 and 30 < lp[1] < 618): return None
    if np.hypot(*(lp - np.asarray(lay['ship']))) < 80 or np.hypot(*(lp - tp)) < 60: return None
    reach = d0 + float(rng.uniform(60, 220))
    ph = (75 - je + int(rng.integers(-45, 46))) % PER
    lay['turret'].append(dict(p=[round(lp[0]), round(lp[1])], kind='laser', aim=round(float(np.degrees(ang)), 1), reach=round(reach), period=PER,
                              phase=round(ph/60, 4)))
    # 빙결탄: 캡슐 앞 길(밀기 1 중반 ~ 캡슐 5프레임 전)을 마주 보며 가로지름
    if jc - 4 <= a + n//2: return None
    js = int(rng.integers(a + n//2, jc - 4))
    q = P[js]; tv = P[js + 1] - P[js - 1]; tv = tv/(np.hypot(*tv) + 1e-9)
    ang = np.arctan2(-tv[1], -tv[0]) + rng.choice([-1, 1])*float(rng.uniform(0.35, 1.1)); bd = np.array([np.cos(ang), np.sin(ang)])
    d0 = float(rng.uniform(120, 320)); sp = q - bd*d0
    if not (30 < sp[0] < 1122 and 30 < sp[1] < 618): return None
    if np.hypot(*(sp - np.asarray(lay['ship']))) < 80 or np.hypot(*(sp - tp)) < 60 or np.hypot(*(sp - lp)) < 60: return None
    if any(np.hypot(*(sp - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 40 for p in lay['planets']): return None
    reach = d0 + float(rng.uniform(60, 200))
    g_s = 30 + int(round((d0 - S.TU_BODY)/(S.SHELL_SPEED/60))) + int(rng.integers(-8, 9))
    lay['turret'].append(dict(p=[round(sp[0]), round(sp[1])], kind='freeze', aim=round(float(np.degrees(ang)), 1), reach=round(reach), period=PER,
                              phase=round(float((g_s - js) % PER)/60, 4)))
    for t_ in lay['turret']:
        a_ = np.radians(t_['aim']); p0 = np.asarray(t_['p'], float)
        e_ = p0 + np.array([np.cos(a_), np.sin(a_)])*t_['reach']
        if not seg_clear(p0, e_, lay['planets'], margin=12): return None
        if not (-20 < e_[0] < 1172 and -20 < e_[1] < 668): return None
    for w in lay['worm']:
        if any(np.hypot(w['p'][0] - t_['p'][0], w['p'][1] - t_['p'][1]) < 60 for t_ in lay['turret']): return None
    return lay


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); kk = 0
    while time.time() - t0 < secs:
        lay = gen(rng)
        if lay is None: continue
        kk += 1; DBG['n'] = kk; cs = score(lay)
        if cs: print(cs, json.dumps(lay), flush=True)
    print('n', kk, DBG, 'time', round(time.time() - t0, 1))
