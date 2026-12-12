# T120c Stage 78 배치 생성(sim31, t120ag 틀): 출발 → 기준 길 위 설치 플라즈마 폭풍(240f/480, 판단 ① L) → 렌즈 자리에서 밀기 시작(판단 ② A)
#  → 급유선 캡슐(주기 240)이 밀기 뒤 길을 가로지름(캡슐 없이는 연료 모자람) → 행성 M 곁을 돌아 Goal(판단 ③ N, N은 연료보다 길 수 있음).
#  칸 조건: 방치(모든 L)·꾹·톡 WIN 0, 출발 창 60~WMAXR×PER, 폭풍 무효 WIN ≥ 1+DDIF, 급유선 없음 WIN ≤ TDIF, |행성 M 중력 끔 −1| ≥ ODIF,
#   중력 끔 ≤ 25%. 정밀 단계: 약화 WIN ≥ 1+WDIF, A 띠의 기준 길 자리 퍼짐 ≤ SPREAD(렌즈가 덮을 수 있게).
#  밀기 전 길은 L과 무관(폭풍은 위험물·캡슐은 연료뿐) → 밀기 시작 자리 = 무추진 길 P[A].
#  사용: python t120cg.py <seed> <초>   → 줄마다 [EXACT ...] + 배치 json
import os, sys, json, time, numpy as np
import sim31 as S
from t111g import circ, bands, seg_clear
from t116ag import C, NX, NY, DISK
PER = int(os.environ.get('PER', 480)); TPER = int(os.environ.get('TPER', 240))
STEPL = int(os.environ.get('STEPL', 20))
AST = int(os.environ.get('AST', 4)); AMAX = int(os.environ.get('AMAX', 100)); As = np.arange(0, AMAX + 1, AST)
AMIN = int(os.environ.get('AMIN', 36)); CLEAR = float(os.environ.get('CLEAR', 20)); MAXF = int(os.environ.get('MAXF', 900))
NST = int(os.environ.get('NST', 3)); NB = int(os.environ.get('NB', 2))
DDIF = float(os.environ.get('DDIF', 0.3)); TDIF = float(os.environ.get('TDIF', 0.3)); ODIF = float(os.environ.get('ODIF', 0.3)); WDIF = float(os.environ.get('WDIF', 0.3))
MINW = int(os.environ.get('MINW', 60)); WMAXR = float(os.environ.get('WMAXR', 0.6)); NWID = float(os.environ.get('NWID', 1.8))
FUW = int(os.environ.get('FUW', 20)); AFR = float(os.environ.get('AFR', 0.5)); RFR = float(os.environ.get('RFR', 0.3))
XMAXF = int(os.environ.get('XMAXF', 1500)); FASTF = int(os.environ.get('FASTF', 600)); FASTR = float(os.environ.get('FASTR', 0.85))
SPREAD = float(os.environ.get('SPREAD', 230)); NX_R = float(os.environ.get('NXR', 1.35))
DBG = dict(n=0, c=0, w=0, wid=0, d=0, t=0, o=0, out=0, ex=0)
RS = dict(pos=0, pl=0, tu=0, sh=0, mg=0, band=0, amin=0, idle=0)
Ls = None


def nmax(lay): return int(round(lay['fuel']*60*NX_R))


def grid(nm, step=NST):
    Ns = np.unique(np.r_[0, 2, np.arange(0, nm + 1, step), nm])
    AA, NN = np.meshgrid(As, Ns, indexing='ij')
    return Ns, AA.ravel(), NN.ravel()


def dep_off(lay): return dict(lay, turret=[dict(t, item='ability_off') if t['kind'] == 'deploy' else t for t in lay['turret']])
def tank_off(lay): return dict(lay, turret=[t for t in lay['turret'] if t['kind'] != 'tanker'])
def pm_off(lay): return dict(lay, planets=[dict(p, item='gravity_off') for p in lay['planets']])
def pm_weak(lay): return dict(lay, planets=[dict(p, item='gravity_down') for p in lay['planets']])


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
    W = np.zeros((len(Ls), len(AA)), bool); F = np.zeros_like(W); U = np.zeros(W.shape)
    for i, L in enumerate(Ls):
        o = S.run(dict(lay, G=list(G), star=None), AA + L, AA + NN + L, L=int(L), maxf=int(L) + XMAXF, **kw)
        W[i] = o['res'] == 1; F[i] = W[i] & (o['fr'] - L <= FASTF); U[i] = o['used']
    exact.F = F; exact.U = U
    return W


def path_of(lay, a, n, L=0):
    o = S.run(lay, [a + L], [a + n + L], L=L, maxf=L + MAXF, trace=True)
    P = np.array(o['tr'])[:, :2, 0]; end = int(o['fr'][0]) - 1 - L if o['fr'][0] > 0 else len(P)
    return P, min(end, len(P))


def score(lay):
    global Ls
    Ls = np.arange(0, PER, STEPL)
    DBG['n'] += 1
    nm = nmax(lay); Ns, AA, NN = grid(nm); sh = (len(Ls), len(As), len(Ns)); K = len(Ls)*len(AA)
    M = cover(lay, AA, NN, clear=True).reshape(*sh, -1); M0 = cover(lay, AA, NN).reshape(*sh, -1)
    bad0 = M0[:, :, 0].any((0, 1)) | M0[:, :, 1].any((0, 1)) | M0[:, 0, :].any((0, 1))
    cand = M.any((0, 1, 2)) & ~bad0
    nm_ = M.reshape(K, -1).sum(0)
    if not cand.any(): return []
    DBG['c'] += 1
    cLc = M.sum((1, 2)); win = (cLc >= RFR*cLc.max(0, keepdims=True)) & (cLc > 0)
    wl = np.array([circ(win[:, c]) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    cand &= (wl >= 60) & (wl <= WMAXR*PER)
    if not cand.any(): return []
    DBG['w'] += 1
    for c in np.where(cand)[0]:
        if M[..., c].sum()/max(M[..., c].any(2).sum(), 1) < NWID: cand[c] = False
    if not cand.any(): return []
    DBG['wid'] += 1
    nd = cover(dep_off(lay), AA, NN).reshape(K, -1).sum(0)
    cand &= nd/np.maximum(nm_, 1) - 1 >= DDIF
    if not cand.any(): return []
    DBG['d'] += 1
    nt = cover(tank_off(lay), AA, NN).reshape(K, -1).sum(0)
    cand &= nt/np.maximum(nm_, 1) <= TDIF
    if not cand.any(): return []
    DBG['t'] += 1
    npm = cover(pm_off(lay), AA, NN).reshape(K, -1).sum(0)
    cand &= np.abs(npm/np.maximum(nm_, 1) - 1) >= ODIF
    if not cand.any(): return []
    DBG['o'] += 1
    Mg = cover(lay, AA, NN, grav=False).reshape(K, -1).sum(0)
    out = []
    for c in np.where(cand)[0]:
        x, y = (c % NX)*C + 12, (c//NX)*C + 12
        if not (50 < x < 1100 and 60 < y < 600) or (x < 380 and y < 140): RS['pos'] += 1; continue
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']): RS['pl'] += 1; continue
        if any(np.hypot(x - t['p'][0], y - t['p'][1]) < 70 for t in lay['turret']): RS['tu'] += 1; continue
        if np.hypot(x - lay['ship'][0], y - lay['ship'][1]) < 180: RS['sh'] += 1; continue
        if Mg[c] > 0.25*nm_[c]: RS['mg'] += 1; continue
        b = bands(As[M[..., c].any((0, 2))], AST)
        if len(b) > NB: RS['band'] += 1; continue
        if b[0][0] < AMIN: RS['amin'] += 1; continue
        if M[..., c].any((0, 2)).mean() > AFR: RS['afr'] = RS.get('afr', 0) + 1; continue
        r = lambda v: v/max(nm_[c], 1)
        out.append((float(min(wl[c], 150)/3 + (1 - r(nt[c]))*20 + min(r(nd[c]) - 1, 1.5)*10 + min(abs(r(npm[c]) - 1), 1)*10), x, y))
    out.sort(key=lambda r_: -r_[0]); out = out[:int(os.environ.get('TOPK', 3))]
    if not out: return []
    DBG['out'] += 1
    Ns = np.arange(0, nm + 1); AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel(); sh = (len(Ls), len(As), len(Ns))
    P0, end0 = path_of(lay, 10**5, 0)
    nf = int(round(lay['fuel']*60)); ex = []
    for _, gx, gy in out:
        W = exact(lay, (gx, gy), AA, NN).reshape(sh); U = exact.U.reshape(sh)
        base = int(W.sum()); fr_ = exact.F.sum()/max(base, 1)
        if fr_ < FASTR or base < MINW or W[:, :, :3].any() or W[:, 0, :].any(): continue
        cL = W.sum((1, 2)); w0 = circ(cL >= RFR*cL.max())*STEPL
        if w0 < 60 or circ(W.any((1, 2)))*STEPL > WMAXR*PER: continue
        ab = bands(As[W.any((0, 2))], AST)
        if len(ab) > NB or ab[0][0] < AMIN or W.any((0, 2)).mean() > AFR: continue
        a0, a1 = ab[0][0], ab[-1][1]
        if a1 >= end0: continue
        Q = P0[a0:a1 + 1]; spread = float(np.hypot(*(Q.max(0) - Q.min(0))))
        if spread > SPREAD: continue
        tq = lay['turret'][0]; sc = np.asarray(tq['p']) + tq['reach']*np.array([np.cos(np.radians(tq['aim'])), np.sin(np.radians(tq['aim']))])
        if np.hypot(*(Q - sc).T).min() < tq['dep']['r'] + 60: continue  # 폭풍·탄 길이 렌즈(밀기 시작 자리)에 안 들어감
        sd = np.linspace(0, 1, 20)[:, None]*(sc - np.asarray(tq['p'])) + np.asarray(tq['p'])
        if min(np.hypot(*(Q - s_).T).min() for s_ in sd) < 50: continue
        dd = {}
        for nm2, fn in (('dep', dep_off), ('tank', tank_off), ('pm', pm_off), ('weak', pm_weak)):
            dd[nm2] = round(float(exact(fn(lay), (gx, gy), AA, NN).sum()/base), 2)
        if os.environ.get('DEB'): print(' ex', gx, gy, w0, base, dd, spread, flush=True)
        if dd['dep'] - 1 < DDIF or dd['tank'] > TDIF or abs(dd['pm'] - 1) < ODIF or dd['weak'] - 1 < WDIF: continue
        DBG['ex'] += 1
        fu = int((W & (U >= 0.7) & (U <= 0.95)).sum())
        if fu < FUW: continue
        NNg = np.broadcast_to(Ns, sh)
        ex.append(('EXACT', lay['fuel'], w0, base, dd, 'hold', int(W[:, :, nf:].sum()), 'fu', fu, 'Nm', round(float(NNg[W].mean()), 1),
                   ab, bands(Ns[W.any((0, 1))], 1), 'spread', round(spread), gx, gy))
    return ex


def gen(rng):
    pc = int(rng.choice([1, 2])); bp, Rp = S.PLANET[pc][:2]
    pp = rng.uniform([420, 170], [900, 480])
    th = rng.uniform(0, 2*np.pi); r0 = rng.uniform(bp + 320, bp + 560)
    sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)])
    if not (60 < sx < 1090 and 60 < sy < 590) or (sx < 380 and sy < 140): return None
    imp = rng.uniform(bp + 40, bp + 160)*rng.choice([-1, 1]); spd = rng.uniform(float(os.environ.get('V0', 150)), float(os.environ.get('V1', 260)))
    to = (pp - np.array([sx, sy]))/r0; nrm = np.array([-to[1], to[0]])
    aim = pp + nrm*imp - np.array([sx, sy]); v = aim/np.hypot(*aim)*spd
    fuel = float(rng.choice([0.5, 0.75])); nf = int(round(fuel*60))
    lay = dict(fuel=fuel, ship=[round(sx), round(sy)], v0=[round(v[0]), round(v[1])], planets=[dict(cls=pc, p=[round(pp[0]), round(pp[1])])],
               G=None, star=None, turret=[], rescue=[], bh=[], bh_item=[])
    P0, end0 = path_of(lay, 10**5, 0)
    if end0 < 120: return None
    a = int(rng.integers(40, 90))
    if a + 20 >= end0: return None
    # 캡슐 길: 밀기 기준 길(a, nf+5)의 밀기 시작 뒤 8~nf+5f 자리를 가로지름
    P, end = path_of(lay, a, nf + 5)
    jc = a + int(rng.integers(8, nf + 6))
    if jc + 2 >= end: return None
    q2 = P[jc]; tv = P[jc + 1] - P[jc - 1]; tv = tv/(np.hypot(*tv) + 1e-9)
    if not (80 < q2[0] < 1070 and 80 < q2[1] < 570): return None
    dev = rng.choice([-1, 1])*float(rng.choice([rng.uniform(np.pi/4, np.pi/2), rng.uniform(np.pi*0.6, np.pi*0.95)]))
    ang2 = np.arctan2(tv[1], tv[0]) + dev; bd = np.array([np.cos(ang2), np.sin(ang2)])
    d0 = float(rng.uniform(120, 340)); tp2 = q2 - bd*d0
    if not (30 < tp2[0] < 1122 and 30 < tp2[1] < 618): return None
    reach2 = d0 + float(rng.uniform(60, 200)); e2 = tp2 + bd*reach2
    if np.hypot(*(tp2 - [sx, sy])) < 80 or not seg_clear(tp2, e2, lay['planets'], margin=-10): return None
    # 폭풍: LATE면 캡슐 뒤 밀기 길 위(jc+8~jc+60), 아니면 밀기 전 길 위(10~23f)
    late = rng.random() < float(os.environ.get('LATE', 0.6))
    if late:
        if jc + 10 >= end - 3: return None
        js = int(rng.integers(jc + 8, min(jc + 60, end - 2))); Pq = P
    else:
        js = int(rng.integers(10, 24)); Pq = P0
    q = Pq[js]; tv = Pq[js + 1] - Pq[js - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
    sr = float(rng.uniform(32, 56)); q = q + nv*rng.uniform(-0.4, 0.4)*sr
    if np.hypot(*(q - [sx, sy])) < sr + 50 or np.hypot(*(q - pp)) < bp + sr + 40 or np.hypot(*(q - q2)) < sr + 50: return None
    ang = float(rng.uniform(0, 2*np.pi)); dvec = np.array([np.cos(ang), np.sin(ang)])
    if abs(dvec @ tv) > 0.7: return None  # 탄은 길을 옆에서 옴(길을 따라 오지 않음)
    reach = float(rng.uniform(140, 300)); tp = q - dvec*reach
    if not (40 < tp[0] < 1110 and 40 < tp[1] < 608) or np.hypot(*(tp - pp)) < bp + 80 or np.hypot(*(tp - [sx, sy])) < 90: return None
    if not seg_clear(tp, q, lay['planets'], margin=10) or np.hypot(*(tp2 - tp)) < 70: return None
    lay['turret'] = [dict(p=[round(tp[0]), round(tp[1])], kind='deploy', aim=round(float(np.degrees(ang)), 1), reach=round(reach, 1),
                          period=PER, phase=round(float(rng.integers(0, PER))/60, 4), dep=dict(kind='storm', r=round(sr))),
                     dict(p=[round(tp2[0]), round(tp2[1])], kind='tanker', aim=round(float(np.degrees(ang2)), 1), reach=round(reach2), period=TPER,
                          phase=round(float(rng.integers(0, TPER))/60, 4))]
    for L in range(0, PER, 20):  # 방치는 모든 출발 프레임에서 실패해야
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
