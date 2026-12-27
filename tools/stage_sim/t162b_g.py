# T162b Stage 150 층 1 생성기(sim44 직접). 붕괴 블랙홀이 왼쪽에서 자라는 2800x1000 지도, 층 1 = 밀기 없음, 출발 L 박자만.
#  [층 1] 빨려 드는 혜성 둘(주기 4·6초, 블랙홀로 휘는 나선, 출발점 지도 밖)의 틈으로 출발 -> 행성 스윙바이 -> 문 A(x < 1700)
#  붕괴 나이는 층 frame(출발 전 포함)이라 L마다 run 하나(shift 묶음 안 씀 — 혜성·붕괴가 shift를 모름).
#  기준: 고운 L 0~719 창 HLO~HHI · 가장 짧은 띠 >= 6f · 혜성마다 관여 >= .3 · 첫 이긴 L < 240 · 연료 0.
# python t162b_g.py <seed> <secs> -> t162b_l1_<seed>.json   ·  python t162b_g.py chk <json> [i]  (고운 격자 재검)
import sys, json, time, math, copy, os, numpy as np
os.environ.setdefault('NUMBA_NUM_THREADS', '12')
import sim44 as M
W, H = 2800, 1000; XMAX = 1700; PER = 720; MF = int(os.environ.get('MF150', 900)); FAIL = {}; V_ = np.array
HLO, HHI = float(os.environ.get('HLO', .15)), float(os.environ.get('HHI', .22)); DIR = os.path.dirname(os.path.abspath(__file__))
LS = np.arange(0, PER, 6); L1 = np.arange(0, PER)
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return V_([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=50, xmax=W): return m < p[0] < xmax - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1; return None
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def lay_of(l, comets=None, hole=True):
    o = {k: copy.deepcopy(v) for k, v in l.items() if k not in ('HA', '_i')}
    if comets is not None: o['comet'] = comets
    if hole and l.get('HA'): o['tess'] = dict(hole=[tuple(l['HA'])], room=None, points=[])
    o['fuel'] = 1e-6
    return o
def one(lay, L, trace=False, maxf=MF):
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter('ignore'); q = M.run(lay, [0], [0], L=int(L), maxf=int(L) + maxf, trace=trace)
    return q
def sweep(l, Ls=LS, trace=False, **kw):
    lay = lay_of(l, **kw); res = []; fr = []; TR = []
    for L in Ls:
        q = one(lay, L, trace); res.append(int(q['res'][0])); fr.append(int(q['fr'][0]))
        if trace:
            T = V_([(a[0][0], a[1][0]) for a in q['tr']]); e = (int(q['fr'][0]) - int(L)) if q['res'][0] > 0 else len(T); TR.append(T[:max(e, 1)])
    return V_(res), V_(fr), TR
def window(w): return float(np.asarray(w).mean())
def wd(w): return 0 if HLO <= w <= HHI else min(abs(w - HLO), abs(w - HHI))
def bands(w):
    w = list(np.asarray(w, bool)); n = len(w)
    if all(w): return [n]
    if not any(w): return []
    s = w.index(False); w = w[s:] + w[:s]; runs = []; k = 0
    for v in w + [False]:
        if v: k += 1
        elif k: runs.append(k); k = 0
    return sorted(runs)
def st0(r):  # 출발 = 붕괴 영향권 가장자리 밖(DS0~DS1): 늦게 떠나면 자란 영향권(390 -> 532 @12초)이 길을 휨 = "기다리면 늦는다"
    U = r.uniform; C = (250., float(round(U(450, 550)))); d = U(float(os.environ.get('DS0', 420)), float(os.environ.get('DS1', 540))); a = U(-60, 60)
    sp = (C[0] + d*math.cos(math.radians(a)), C[1] + d*math.sin(math.radians(a))); va = a + r.choice([-1, 1])*U(40, 100)
    if va > 90 or va < -90: va = a + (U(40, 90) if va < a else -U(40, 90))
    return dict(ship=rd(sp), v0=rd(U(170, 250)*u(va)), wb=(0, 0, W, H), margin=140., vmax=float(round(U(380, 460))),
                G=(2650., 500.), collapse=dict(p=C, age0=0.0), planets=[], comet=[])
def idle(l, L=60):
    q = one(lay_of(l, hole=False), L, True); T = V_([(a[0][0], a[1][0]) for a in q['tr']])
    e = (int(q['fr'][0]) - L) if q['res'][0] > 0 else len(T); return T[:e]
def st_planet(r, l):
    T = idle(l); ks = [k for k in range(60, min(len(T), 300)) if inb(T[k], 170, XMAX - 150)]
    if not ks: return no('p0')
    for _ in range(10):
        cls = int(r.choice([1, 2])); R, gr = M.PLANET[cls][:2]; k = int(r.choice(ks))
        h = math.atan2(*(T[min(k + 2, len(T) - 1)] - T[max(k - 2, 0)])[::-1]); n_ = V_([-math.sin(h), math.cos(h)])
        p = T[k] + r.choice([-1, 1])*r.uniform(R + 90, gr - 10)*n_
        if not inb(p, R + 110, XMAX) or dist(p, l['ship']) < 300 or dist(p, l['collapse']['p']) < 650: no('p1'); continue
        l['planets'] = [dict(p=rd(p), cls=cls)]; return True
    return no('p2')
def mk_comet(r, l, X, P):
    C = l['collapse']['p']; s = float(r.choice([-1, 1])*r.uniform(.3, .9)); ux = float(r.uniform(.25, .6))
    rx = dist(X, C); thx = math.atan2(X[1] - C[1], X[0] - C[0]); r0 = rx/(1 - ux); th0 = thx + s*math.log(1 - ux)
    p = (C[0] + r0*math.cos(th0), C[1] + r0*math.sin(th0))
    if inb(p, -40): return None  # 출발점은 지도 밖
    # 위상: 길 칸 X를 지나는 때가 출발 뒤 그 칸 도착쯤이 되게(여기선 고르게 흩음)
    return dict(p=rd(p), hyper=True, period=P, phase=round(float(r.uniform(0, P)), 3), spin=round(s, 3))
def st_comets(r, l):
    for _ in range(20):
        T = idle(l); ks = [k for k in range(30, min(len(T), 220)) if inb(T[k], 60, XMAX)]
        if len(ks) < 10: return no('c0')
        cs = []
        for P, (a, b) in [(4.0, (0, len(ks)//2)), (6.0, (len(ks)//3, len(ks))), (3.0, (0, len(ks)))][:int(os.environ.get('NC', 2))]:
            c = None
            for _ in range(12):
                c = mk_comet(r, l, T[ks[int(r.integers(a, max(a + 1, b)))]], P)
                if c: break
            if not c: break
            cs.append(c)
        if len(cs) < int(os.environ.get('NC', 2)): no('c1'); continue
        l['comet'] = cs
        res, _, _ = sweep(l, hole=False)
        sv = float(np.isin(res, (0,)).mean() + (res == 4).mean())
        if sv < float(os.environ.get('SV0', .14)): no('c2'); continue
        return True
    l['comet'] = []; return None
def st_holeA(r, l):
    res, fr, TR = sweep(l, trace=True, hole=False)
    ok = [i for i, T in enumerate(TR) if len(T) > 160]
    if len(ok) < 6: return no('a0')
    pool = []
    for _ in range(int(os.environ.get('NHA', 400))):
        T = TR[int(r.choice(ok))]; k = int(r.integers(120, len(T) - 1)); p = T[k]
        if inb(p, 80, XMAX) and p[0] > l['ship'][0] + 400 and dist(p, l['planets'][0]['p']) > M.PLANET[l['planets'][0]['cls']][0] + 90 and dist(p, l['collapse']['p']) > 650: pool.append(p)
    if not pool: return no('a2')
    P_ = V_(pool); est = np.zeros(len(P_))
    for T in TR:
        if len(T) < 2: continue
        d = np.hypot(P_[:, None, 0] - T[None, :, 0], P_[:, None, 1] - T[None, :, 1]).min(1); est += d < float(os.environ.get('HR', 30))
    est /= len(TR); o_ = np.argsort(np.abs(est - .18)); cand = [P_[i] for i in o_[:int(os.environ.get('NHT', 8))] if .08 < est[i] < .32]
    if os.environ.get('DBGA'): print('est', np.round(np.sort(est)[::max(1, len(est)//12)], 2), flush=True)
    best = None
    for p in cand:
        l2 = dict(l, HA=rd(p)); s = window(sweep(l2)[0] == 17)
        if os.environ.get("DBGA"): print("ha", round(s, 3), flush=True)
        if wd(s) > .04: continue
        wf = sweep(l2, Ls=L1)[0] == 17; s = window(wf); bb = bands(wf); d = wd(s) + (0 if bb and bb[0] >= 6 else .05) + (0 if wf[:240].any() else .05)
        if best is None or d < best[0]: best = (d, l2, s, bb, wf)
        if d == 0: break
    if best is None: return no('a1')
    if best[0] > 0: return no('aw')
    return best[1:]
def inv(l, wf):
    n0 = max(1, int(wf.sum())); out = []
    for i in range(len(l['comet'])):
        cs = [c for j, c in enumerate(l['comet']) if j != i]; w2 = sweep(l, Ls=L1, comets=cs)[0] == 17; out.append(round(float((wf ^ w2).sum())/n0, 2))
    return out
def gen(seed, secs):
    r = np.random.default_rng(seed); t0 = time.time(); out = []; st = dict(base=0, co=0, ha=0)
    while time.time() - t0 < secs:
        l = st0(r)
        if not st_planet(r, l): continue
        st['base'] += 1
        if not st_comets(r, l): continue
        st['co'] += 1
        res = st_holeA(r, l)
        if not res: continue
        l, w, bb, wf = res; st['ha'] += 1; iv = inv(l, wf)
        if min(iv) < .3: no('inv'); continue
        wl = np.nonzero(wf)[0]
        l['_i'] = dict(late=round(float(wf[360:].mean()), 3), w1=round(w, 3), band1=bb[:3], inv=iv, n1=int(wf.sum()), L0=int(wl[0]), Lmid=int(wl[len(wl)//2])); out.append(l)
        print('ok', len(out), l['_i'], flush=True)
        json.dump(out, open(os.path.join(DIR, f't162b_l1_{seed}.json'), 'w'), indent=0)
    print('stages', st, 'FAIL', dict(sorted(FAIL.items(), key=lambda x: -x[1])), flush=True)
    return out
if __name__ == '__main__':
    if sys.argv[1] == 'chk':
        Ls_ = json.load(open(sys.argv[2])); idx = [int(sys.argv[3])] if len(sys.argv) > 3 else range(len(Ls_))
        for i in idx:
            l = Ls_[i]; res, fr, _ = sweep(l, Ls=L1); wf = res == 17; cnt = {int(k): int((res == k).sum()) for k in np.unique(res)}
            print(i, 'w', round(window(wf), 3), 'bands', bands(wf)[:4], 'codes', cnt, 'inv', inv(l, wf), 'firstL', int(np.nonzero(wf)[0][0]) if wf.any() else None, flush=True)
    else:
        gen(int(sys.argv[1]), float(sys.argv[2]))
