# T162c Stage 150 층 2 생성기(sim44 직접). 입력 t162b_L1.json(층 1 지도 그대로 — 출발·행성 M·혜성 둘·붕괴 블랙홀).
#  [층 2] 붕괴 나이 age0 = A2(초)에서 시작 -> 출발점이 이미 자란 영향권에 끌림(● 없으면 전부 지평선) -> 출발 L + 밀기(A 뒤 N)
#         -> ● 초가속 반사판(×1.4, 방 A 답)에 튕겨 빠져나옴 -> 붕괴로 끌려가는 문 B(pull 8초, frame 0부터)를 따라잡음.
#  문 B 후보 = ● 있는 다발만 지나는 "되짚은 시작 자리": 프레임 f 우주선 P에서 HB = (P − C·s)/(1 − s), s = min(f/pull_f, 1)².
#  기준: 고운 L(1f) 창 HLO~HHI · 가장 짧은 띠 >= 6f · ● 없이 문 B 0 · 방치(밀기 없음) 0 · 첫 이긴 L < 240.
# python t162c_g.py <seed> <secs> -> t162c_l2_<seed>.json   ·  python t162c_g.py chk <json> [i]
import sys, json, time, math, copy, os, numpy as np, warnings
os.environ.setdefault('NUMBA_NUM_THREADS', '12')
import sim44 as M, t162b_g as G
warnings.simplefilter('ignore')
DIR = os.path.dirname(os.path.abspath(__file__)); W, H, XMAX, PER = 2800, 1000, 1700, 720; FAIL = {}; V_ = np.array
HLO, HHI = float(os.environ.get('HLO', .15)), float(os.environ.get('HHI', .22)); PULL = 8.0; MF = int(os.environ.get('MF2', 900))
SRC = json.load(open(os.path.join(DIR, 't162b_L1.json'))); C = tuple(SRC['l1']['collapse']['p'])
def no(t): FAIL[t] = FAIL.get(t, 0) + 1; return None
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def lay2(l, ans=True, hole=True):
    o = {k: copy.deepcopy(v) for k, v in SRC['l1'].items() if k not in ('HA', '_i')}
    o['collapse'] = dict(o['collapse'], age0=float(l['age2'])); o['fuel'] = float(l['fu2'])
    if ans and l.get('EA'):
        for k, v in l['EA'].items(): o[k] = list(o.get(k, [])) + copy.deepcopy(list(v))
    if hole and l.get('HB'): o['tess'] = dict(hole=[tuple(l['HB'])], room=None, points=[], pull=float(l.get('pull2', PULL)))
    return o
def runL(lay, L, AN, trace=False, maxf=MF):
    A = [int(L + a) for a, n in AN]; B = [int(L + a + n) for a, n in AN]
    return M.run(lay, A, B, L=int(L), maxf=int(L) + maxf, trace=trace)
def ANg(l, sA=8, sN=4, nA=30):
    t = int(round(l['fu2']*60)); return [(a, n) for a in range(0, nA*sA, sA) for n in range(3, t + 1, sN)]
def grid(l, Ls, AN, **kw):  # L x (A,N) -> 문 B bool
    lay = lay2(l, **kw); return V_([runL(lay, L, AN)['res'] == 17 for L in Ls])
def paths(q, L):  # 층 frame에 맞춘 궤적(출발 전 L 프레임 = 출발 자리, 죽은 뒤 NaN)
    tr = q['tr']; X = V_([a[0] for a in tr]); Y = V_([a[1] for a in tr]); n = X.shape[1]
    end = np.where(q['res'] > 0, q['fr'] - L, len(tr)); fr = np.arange(len(tr))[:, None]
    m = fr < end[None]; X = np.where(m, X, np.nan); Y = np.where(m, Y, np.nan); sp = SRC['l1']['ship']
    return np.vstack([np.full((L, n), sp[0]), X]), np.vstack([np.full((L, n), sp[1]), Y])
def bundle(r, l, nL=40, nAN=24):
    Ls = np.sort(r.integers(0, 360, nL)); t = int(round(l['fu2']*60))
    AN = [(int(r.integers(0, 240)), int(r.integers(3, t + 1))) for _ in range(nAN)]; return Ls, AN
def trace_b(l, Ls, AN, nf=640, **kw):
    lay = lay2(l, **kw); XS = []; YS = []
    for L in Ls:
        q = runL(lay, L, AN, trace=True, maxf=nf); X, Y = paths(q, int(L)); XS.append(X[:nf]); YS.append(Y[:nf])
    pad = lambda X: np.vstack([X, np.full((nf - X.shape[0], X.shape[1]), np.nan)])
    return np.hstack([pad(x) for x in XS]), np.hstack([pad(y) for y in YS])
def door_d(X, Y, HB, pull, step=2, dmin=120.):  # 우주선마다 끌리는 문 B와의 최소 거리(문이 중심 dmin 안에 들기 전까지)
    pf = pull*60; best = np.full(X.shape[1], np.inf)
    for f in range(0, X.shape[0], step):
        s = min(f/pf, 1.)**2; dx = HB[0] + (C[0] - HB[0])*s; dy = HB[1] + (C[1] - HB[1])*s
        if math.hypot(dx - C[0], dy - C[1]) < dmin: break
        d = np.hypot(X[f] - dx, Y[f] - dy); best = np.fmin(best, d)
    return best
def st_refl(r, l):  # ● 자리: ● 없는 다발의 길 위(지평선으로 떨어지는 중), 튕긴 방향 = 붕괴 중심에서 바깥쪽으로
    Ls, AN = bundle(r, l); X0, Y0 = trace_b(l, Ls, AN, ans=False, hole=False); n = X0.shape[1]; pl = float(l['pull2'])
    HBs = [(x, y) for x in range(120, XMAX - 79, 40) for y in range(100, H - 99, 40) if math.hypot(x - C[0], y - C[1]) > 600
           and dist((x, y), l['ship']) > 300 and dist((x, y), SRC['l1']['HA']) > 200 and dist((x, y), SRC['l1']['planets'][0]['p']) > M.PLANET[1][0] + 80]
    f0 = {hb: float((door_d(X0, Y0, hb, pl, 3) < 26).mean()) for hb in HBs}  # ● 없는 다발이 문에 닿는 몫(참고 — INBOX 12-26 22:45: 필요성 거름은 막지 않음)
    for _ in range(int(os.environ.get('NR', 14))):
        i = int(r.integers(n)); col = X0[:, i]; e = int(np.sum(~np.isnan(col))) - 3
        Li = int(Ls[i // len(AN)])
        if e - Li < 80: no('r1'); continue
        f = int(r.integers(Li + 30, min(e, Li + 360))); p = V_([X0[f, i], Y0[f, i]]); d_in = V_([X0[f, i] - X0[f-2, i], Y0[f, i] - Y0[f-2, i]]); d_in /= np.hypot(*d_in) + 1e-9
        if not G.inb(p, 90, XMAX) or dist(p, C) < 330 or dist(p, l['ship']) < 120 or dist(p, SRC['l1']['planets'][0]['p']) < 120: no('r2'); continue
        aw = math.atan2(p[1] - C[1], p[0] - C[0]) + r.uniform(-1.1, 1.1); d_out = V_([math.cos(aw), math.sin(aw)])
        nv = d_out - d_in
        if np.hypot(*nv) < .6: no('r3'); continue
        sa = math.atan2(nv[0], -nv[1])
        l2 = dict(copy.deepcopy(l), EA=dict(refl=[dict(p=G.rd(p), ang=round(sa, 4), len=float(round(r.uniform(100, 130))), boost=True, hyper=True)]))
        X1, Y1 = trace_b(l2, Ls, AN, hole=False); XI, YI = trace_b(l2, np.arange(0, PER, 3), [(0, 0)], hole=False)
        cand = []
        for hb in HBs:
            if dist(hb, p) < 150: continue
            fr_ = float((door_d(X1, Y1, hb, pl, 2) < 26).mean())
            if fr_ > .004 and fr_ > 2*f0[hb] and door_d(XI, YI, hb, pl, 2).min() > float(os.environ.get('DI0', 45)): cand.append((fr_, hb))
        if os.environ.get('DBG'): print('cand', len(cand), sorted([round(c_[0], 3) for c_ in cand])[-5:], flush=True)
        if not cand: no('r4'); continue
        SCT = float(os.environ.get('SCT', .03)); cand.sort(key=lambda x: abs(x[0] - SCT)); best = None
        for sc, hb in cand[:int(os.environ.get('NHB', 8))]:
            l3 = dict(copy.deepcopy(l2), HB=G.rd(hb)); Lc = np.arange(0, PER, 8); ANc = ANg(l3)
            g = grid(l3, Lc, ANc); w = float(g.any(1).mean())
            if os.environ.get('DBG'): print('w2c', round(w, 3), 'sc', round(sc, 3), flush=True)
            if G.wd(w) > .05: no('r5'); continue
            if (grid(l3, np.arange(0, PER, 2), [(0, 0)])).any(): no('ri'); continue  # 방치 0
            L1 = np.arange(0, PER); g1 = grid(l3, L1, ANg(l3, 6, 3, 40)); wf = g1.any(1); s = G.window(wf); bb = G.bands(wf)
            d = G.wd(s) + (0 if bb and bb[0] >= 6 else .05) + (0 if wf[:240].any() else .05)
            if d == 0:
                wf0 = grid(l3, L1, ANg(l3, 6, 3, 40), ans=False).any(1); iv = float((wf ^ wf0).sum())/max(1, int(wf.sum()))
                if os.environ.get('DBG'): print('inv', round(iv, 2), 'w0', round(float(wf0.mean()), 3), flush=True)
                if iv < float(os.environ.get('IV0', .3)): no('rv'); continue
                l3['_inv'] = round(iv, 2); l3['_w0'] = round(float(wf0.mean()), 3)
            if best is None or d < best[0]: best = (d, l3, s, bb, wf)
            if d == 0: break
        if best and best[0] == 0: return best[1:]
        no('rw')
    return None
def gen(seed, secs):
    r = np.random.default_rng(seed); t0 = time.time(); out = []
    while time.time() - t0 < secs:
        l = dict(ship=SRC['l1']['ship'], age2=float(r.choice([float(x) for x in os.environ.get('AGES', '6,8,10,12').split(',')])), fu2=round(float(r.uniform(.45, .7)), 2), pull2=float(r.choice([float(x) for x in os.environ.get('PULLS', '4,5,6').split(',')])))
        if os.environ.get('DBG'): print('try', l, flush=True)
        res = st_refl(r, l)
        if not res: continue
        l, s, bb, wf = res; wl = np.nonzero(wf)[0]
        l['_i'] = dict(inv=l.pop('_inv'), w0=l.pop('_w0'), w2=round(s, 3), band2=bb[:3], n2=int(wf.sum()), L0=int(wl[0]), Lmid=int(wl[len(wl)//2])); out.append(l)
        print('ok', len(out), l['age2'], l['fu2'], l['pull2'], l['_i'], flush=True)
        json.dump(out, open(os.path.join(DIR, f't162c_l2_{seed}.json'), 'w'), indent=0)
    print('FAIL', dict(sorted(FAIL.items(), key=lambda x: -x[1])), flush=True); return out
if __name__ == '__main__':
    if sys.argv[1] == 'chk':
        Ls_ = json.load(open(sys.argv[2])); idx = [int(sys.argv[3])] if len(sys.argv) > 3 else range(len(Ls_))
        for i in idx:
            l = Ls_[i]; g1 = grid(l, np.arange(0, PER), ANg(l, 6, 3, 40)); wf = g1.any(1)
            print(i, 'w', round(G.window(wf), 3), 'bands', G.bands(wf)[:4], 'noRefl', int(grid(l, np.arange(0, PER, 4), ANg(l), ans=False).sum()), 'firstL', int(np.nonzero(wf)[0][0]) if wf.any() else None, flush=True)
    else:
        gen(int(sys.argv[1]), float(sys.argv[2]))
