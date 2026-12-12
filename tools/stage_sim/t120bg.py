# T120b Stage 77 배치 생성(sim31, t120ag 틀): 우주선 앞 은하수 길 입구 → 길(Catmull) → 출구 뒤 기준 길에 설치탄이 까는 바람 띠(240f).
#  띠가 켜진 동안 지나야 옆으로 밀려 Goal 쪽(판단 ① 출발 L = 길 타는 때, ② 밀기 시작 A = 내릴 때(길 위에서 밀면 빨리 내림)).
#  띠 뒤 길 옆 행성 M이 길이 N을 가른다(③). 레이저 포대가 길·출구 뒤를 가로지름(지름길 = 레이저 능력 무효).
#  칸 조건: 방치(모든 L)·꾹·톡 WIN 0, 출발 창 60~WMAXR×PER, 설치 무효 WIN ≤ 1−DDIF, 레이저 무효 ≥ 1+LDIF, |행성 M 끔 −1| ≥ ODIF.
#  사용: python t120bg.py <seed> <초>   → 줄마다 [EXACT ...] + 배치 json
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


def afrac(W):  # L마다 이기는 A 비율의 평균(판단 ② = 그 L에서 고를 A 폭)
    X = W.any(2); r = X[X.any(1)]
    return float(r.mean()) if len(r) else 1.0


def grid(nf):
    Ns = np.unique(np.r_[0, 2, np.arange(0, nf + 1, NST), nf])
    AA, NN = np.meshgrid(As, Ns, indexing='ij')
    return Ns, AA.ravel(), NN.ravel()


def dep_off(lay): return dict(lay, turret=[dict(t, item='ability_off') if t['kind'] == 'deploy' else t for t in lay['turret']])
def mag_off(lay): return dict(lay, turret=[dict(t, item='ability_off') if t['kind'] == 'laser' else t for t in lay['turret']])  # 레이저 무효(지름길)
LDIF = float(os.environ.get('LDIF', 0.3)); PM = float(os.environ.get('PM', 40)); MGR = float(os.environ.get('MGR', 0.4))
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
    cand &= nmg/np.maximum(nm_, 1) - 1 >= LDIF
    if not cand.any(): return []
    DBG['m'] += 1
    npm = cover(pm_off(lay), AA, NN).reshape(K, -1).sum(0)
    cand &= np.abs(npm/np.maximum(nm_, 1) - 1) >= ODIF
    if not cand.any(): return []
    DBG['o'] += 1
    Mg = cover(lay, AA, NN, grav=False).reshape(K, -1).sum(0)
    dp = np.asarray(lay['turret'][0]['p']) + lay['turret'][0]['reach']*np.array([np.cos(np.radians(lay['turret'][0]['aim'])), np.sin(np.radians(lay['turret'][0]['aim']))])
    dR = float(max(lay['turret'][0]['dep']['size']))/2 + 10; RP = np.array(lay['rail'][0]['pts'], float)
    if os.environ.get('DEB'):
        cs_ = np.where(cand)[0]
        print(' L', len(cs_), [((c % NX)*C + 12, (c//NX)*C + 12, int(wl[c]), int(nm_[c]), round(nd[c]/max(nm_[c],1),2), round(nmg[c]/max(nm_[c],1),2), round(Mg[c]/max(nm_[c],1),2), round(afrac(M[..., c]),2)) for c in cs_[:12]], flush=True)
    out = []
    for c in np.where(cand)[0]:
        x, y = (c % NX)*C + 12, (c//NX)*C + 12
        if not (PM < x < 1152 - PM and PM < y < 648 - PM) or (x < 380 and y < 140): RS['pos'] += 1; continue
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 50 for p in lay['planets']) or np.hypot(x - dp[0], y - dp[1]) < dR or np.hypot(RP[:, 0] - x, RP[:, 1] - y).min() < 50: RS['pl'] += 1; continue
        if any(np.hypot(x - t['p'][0], y - t['p'][1]) < 70 for t in lay['turret']): RS['tu'] += 1; continue
        if np.hypot(x - lay['ship'][0], y - lay['ship'][1]) < 180: RS['sh'] += 1; continue
        if Mg[c] > MGR*nm_[c]: RS['mg'] += 1; continue
        b = bands(As[M[..., c].any((0, 2))], AST)
        if len(b) > NB: RS['band'] += 1; continue
        if b[0][0] < AMIN: RS['amin'] += 1; continue
        if afrac(M[..., c]) > AFR: RS['afr'] = RS.get('afr', 0) + 1; continue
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
        if os.environ.get('DEB'): print(' ex0', gx, gy, base, round(fr_, 2), bool(W[:, :, :3].any()), flush=True)
        if fr_ < FASTR: continue
        if base < MINW or W[:, :, :3].any(): continue
        cL = W.sum((1, 2)); w0 = circ(cL >= RFR*cL.max())*STEPL
        if w0 < 60 or circ(W.any((1, 2)))*STEPL > WMAXR*PER: continue
        dd = {}
        for nm, fn in (('dep', dep_off), ('mag', mag_off), ('pm', pm_off)):
            dd[nm] = round(float(exact(fn(lay), (gx, gy), AA, NN).sum()/base), 2)
        if os.environ.get('DEB'): print(' ex', gx, gy, w0, base, dd, flush=True)
        dd['rail'] = round(float(exact(lay, (gx, gy), AA, NN, rail_on=False).sum()/base), 2)
        if dd['dep'] - 1 > -DDIF or dd['mag'] - 1 < LDIF or abs(dd['pm'] - 1) < ODIF: continue
        DBG['ex'] += 1
        if os.environ.get('DUMP'): open(os.environ['DUMP'], 'a').write(json.dumps(dict(lay=lay, G=[int(gx), int(gy)], dd=dd)) + '\n')
        best = None
        for nf2 in range(nf, max(nf//3, 8), -1):  # 연료를 뒤에서 고름: 이기는 N이 연료의 70~95%에 오도록
            Wc = W[:, :, :nf2 + 1]; b2 = int(Wc.sum())
            if b2 < MINW or Wc[:, 0, nf2].any() or Wc[:, :, nf2].sum() > HOLDR*b2: continue
            fu = int(Wc[:, :, int(np.ceil(0.7*nf2)):int(np.floor(0.95*nf2)) + 1].sum())
            if best is None or fu > best[0]: best = (fu, nf2)
        if os.environ.get('DEB'): print(' fu', best, flush=True)
        if best is None or best[0] < FUW: continue
        fu, nf2 = best; W = W[:, :, :nf2 + 1]; Ns2 = Ns[:nf2 + 1]; sh2 = W.shape; base = int(W.sum())
        ab = bands(As[W.any((0, 2))], AST)
        if ab[0][0] < AMIN: continue
        if afrac(W) > AFR: continue
        rl = runlen(W)
        if rl < RUNW: continue
        cL = W.sum((1, 2)); w0 = circ(cL >= RFR*cL.max())*STEPL
        if w0 < 60: continue
        NNg = np.broadcast_to(Ns2, sh2)
        ex.append(('EXACT', round(nf2/60, 4), PER, w0, base, dd, 'hold', int(W[:, :, -1].sum()),
                   'run', round(rl, 1), 'fu', fu, 'fu_r', round(fu/base, 2), 'Nm', round(float(NNg[W].mean()), 1),
                   ab, bands(Ns2[W.any((0, 1))], 1), gx, gy))
    return ex


def path_of(lay, a, n):
    o = S.run(lay, [a], [a + n], L=0, maxf=MAXF, trace=True)
    P = np.array(o['tr'])[:, :2, 0]; end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(P)
    return P, min(end, len(P))


def path_of(lay, a, n):
    o = S.run(lay, [a], [a + n], L=0, maxf=MAXF, trace=True)
    P = np.array(o['tr'])[:, :2, 0]; end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(P)
    path_of.bf = int(o['board_f'][0])
    return P, min(end, len(P)), int(o['exit_f'][0])


def inmap(q, m): return m < q[0] < 1152 - m and m < q[1] < 648 - m


def in_rect(pts, c, ang, size, m):
    ca, sa = np.cos(ang), np.sin(ang); r = pts - c
    lx = r[:, 0]*ca + r[:, 1]*sa; ly = -r[:, 0]*sa + r[:, 1]*ca
    return (np.abs(lx) < size[0]/2 + m) & (np.abs(ly) < size[1]/2 + m)


def gen(rng):
    sx, sy = rng.uniform(70, 260), rng.uniform(170, 540)
    th = rng.uniform(-1.0, 1.0) + (0 if rng.random() < 0.8 else np.pi/2*rng.choice([-1, 1]))
    d = np.array([np.cos(th), np.sin(th)]); spd = rng.uniform(float(os.environ.get('V0', 110)), float(os.environ.get('V1', 220)))
    g0 = np.array([sx, sy]) + d*rng.uniform(50, 110)
    pts = [g0]; h = th
    for _ in range(int(rng.integers(int(os.environ.get('RS0', 3)), int(os.environ.get('RS1', 6))))):
        h += rng.uniform(-0.9, 0.9); q = pts[-1] + np.array([np.cos(h), np.sin(h)])*rng.uniform(float(os.environ.get('RL0', 80)), float(os.environ.get('RL1', 160)))
        if not inmap(q, 60): return None
        pts.append(q)
    RP = np.array(pts)
    fuel = float(rng.choice([0.75, 1.0])); nf = int(round(fuel*60))
    lay = dict(fuel=fuel, ship=[round(sx), round(sy)], v0=[round(d[0]*spd), round(d[1]*spd)], planets=[],
               rail=[dict(pts=[[round(p[0]), round(p[1])] for p in RP])], G=None, star=None, turret=[], rescue=[], bh=[], bh_item=[])
    lay['rail'][0]['pts'] = [list(map(float, p)) for p in lay['rail'][0]['pts']]
    a = int(rng.integers(AMIN, 60)); n = int(rng.integers(nf//3, nf + 1))
    P, end, ex = path_of(lay, a, n); bf = path_of.bf
    if ex <= 0 or end < ex + 60 or bf < 0 or ex - bf < 30: return None
    # 설치 바람 띠: 출구 뒤 기준 길 위
    jw = int(rng.integers(ex + 8, min(ex + 70, end - 30)))
    tv = P[jw + 1] - P[jw - 1]; tv = tv/(np.hypot(*tv) + 1e-9)
    side = rng.choice([-1, 1]); wang = np.arctan2(tv[1], tv[0]) + side*rng.uniform(np.pi/3, 2*np.pi/3)
    size = [float(rng.integers(8, 15)*16), float(rng.integers(8, 17)*16)]
    wv = np.array([np.cos(wang), np.sin(wang)])
    q = P[jw] + wv*rng.uniform(-0.3, 0.3)*size[0]
    if not inmap(q, max(size)/2 + 10): return None
    from sim15 import rail_poly
    poly, _ = rail_poly(lay['rail'][0]['pts'])
    if in_rect(poly, q, wang, size, 20).any(): return None
    dang = rng.uniform(0, 2*np.pi); dvec = np.array([np.cos(dang), np.sin(dang)]); reach = float(rng.uniform(max(size)/2 + 60, max(size)/2 + 260))
    tp = q - dvec*reach
    if not inmap(tp, 40) or np.hypot(*(tp - [sx, sy])) < 90 or np.hypot(*(poly - tp).T).min() < 40: return None
    per = int(rng.choice(PERS))
    dep = dict(p=[round(tp[0]), round(tp[1])], kind='deploy', aim=round(float(np.degrees(dang)), 1), reach=round(reach, 1), period=per,
               phase=round(float(rng.integers(0, per))/60, 4), dep=dict(kind='wind', size=size, ang=round(float(np.degrees(wang)), 1)))
    lay['turret'] = [dep]
    lon = dict(lay, turret=[], wind=[dict(p=[float(q[0]), float(q[1])], size=size, ang=float(np.degrees(wang)))])
    P2, end2, ex2 = path_of(lon, a, n)
    if end2 < jw + 40: return None
    # 행성 M: 띠 뒤 길 옆
    jb = int(rng.integers(jw + 15, min(jw + 150, end2 - 2))) if jw + 15 < end2 - 2 else None
    if jb is None: return None
    tv = P2[jb + 1] - P2[jb - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
    pc = int(rng.choice([0, 1, 2])); pb = S.PLANET[pc][0]
    pm = P2[jb] + nv*rng.choice([-1, 1])*float(rng.uniform(pb + 50, pb + 180))
    if not inmap(pm, pb + 30): return None
    if np.hypot(*(poly - pm).T).min() < pb + 40 or in_rect(pm[None], q, wang, size, pb + 10).any() or np.hypot(*(pm - tp)) < pb + 60 or np.hypot(*(pm - [sx, sy])) < pb + 80: return None
    lay['planets'].append(dict(cls=pc, p=[round(pm[0]), round(pm[1])]))
    # 레이저: 출발 ~ 띠 앞 기준 길 한 점을 가로지름(박자 240)
    j0 = int(rng.integers(bf + 5, ex - 5)) if os.environ.get('LRAIL', '1') == '1' else int(rng.integers(5, jw))
    qq = P[j0]; tv = P[j0 + 1] - P[j0 - 1]; tv = tv/(np.hypot(*tv) + 1e-9)
    if not inmap(qq, 80): return None
    ang = np.arctan2(tv[1], tv[0]) + rng.choice([-1, 1])*(np.pi - rng.uniform(float(os.environ.get('LD0', 0.1)), float(os.environ.get('LD1', 0.3)))); bd = np.array([np.cos(ang), np.sin(ang)])
    d0 = float(rng.uniform(80, 240)); lp = qq - bd*d0
    if not inmap(lp, 40) or np.hypot(*(lp - [sx, sy])) < 70 or np.hypot(*(lp - tp)) < 60 or np.hypot(*(poly - lp).T).min() < 40: return None
    lr = d0 + float(rng.uniform(60, 220)); e = lp + bd*lr
    if not seg_clear(lp, e, lay['planets'], margin=12): return None
    if any(np.hypot(*(lp - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 40 for p in lay['planets']): return None
    lay['turret'].append(dict(p=[round(lp[0]), round(lp[1])], kind='laser', aim=round(float(np.degrees(ang)), 1), reach=round(lr), period=240,
                              phase=round(float(rng.integers(0, 240))/60, 4)))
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
