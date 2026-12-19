# T142g Stage 117 퍼즐 생성기(t142a_g 밀기 둘 틀 + 강화판 D): 원본 지자기(출발 길, 색 = L) → 밀기 1 [L+a1, +N1)이 캐링턴에 드는 때
#  (두 번 뒤집힘 S/U) → 붉은 요정 부채꼴 급유(연료 vs 열) → 밀기 2 [B1+g, +N2) → 밀리초 펄서 · 행성 S 곁 → 마그네타 SGR 링 사이 Goal.
#  박자 PER 300 = SGR. 원본 지자기 flip 1.25초(주기 150f), 캐링턴 flip 1.0초 → 반주기 30f, 밀리초 펄서 원본 1.0/1.5초 → 30/45f.
# python t142g_g.py <seed> <secs> → t142g_g_<seed>.json  (sim37, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, numpy as np, sim37
from scipy.ndimage import distance_transform_edt
W_, H_ = 1600, 756
PER = 300
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def side(r): return 1 if r.random() < .5 else -1
def nmax(l): return int(np.ceil(l['fuel']*60)) + 2
N2MAX = int(os.environ.get('N2MAX', 40))
KEYS = (('res', np.int8, 'res'), ('used', np.float32, 'used'), ('spr', np.int16, 'sprite_f'), ('geo', np.int16, 'geo_f'),
        ('mgr', np.int16, 'mgr_f'), ('heat', np.float32, 'peak_heat'), ('got', bool, 'got'), ('fr', np.int16, 'fr'))
def axes(l, st):
    sL, sA, sN, sG, sM = st
    return (np.arange(0, PER, sL), np.arange(0, int(os.environ.get('AMAX', 120)), sA), np.arange(0, nmax(l) + 1, sN),
            np.arange(0, int(os.environ.get('GMAX', 240)), sG), np.arange(0, N2MAX + 1, sM))
def lattice(l, st=(10, 8, 3, 16, 4), ax=None, **kw):
    ax = ax or axes(l, st); LS = ax[0]
    g = np.meshgrid(*ax[1:], indexing='ij'); a1, n1, gg, n2 = (x.ravel() for x in g); sh = tuple(len(x) for x in ax)
    out = {k: np.zeros(sh, t) for k, t, _ in KEYS}
    for i, L in enumerate(LS):
        A = L + a1; B = A + n1; A2 = B + gg; B2 = A2 + n2
        q = sim37.run(l, A, B, A2=A2, B2=B2, L=int(L), maxf=int(L) + 1500, **kw)
        for k, t, s in KEYS: out[k][i] = np.asarray(q[s]).reshape(sh[1:])
    return ax, out
def depth(M, st):
    if not M.any(): return 0.0
    M = np.pad(M, ((0, 0),)*4 + ((0, 1),))
    return float(distance_transform_edt(M, sampling=st).max())
def P(l, ab, strong=None): return [p for p in l['planets'] if p.get('ab') == ab and (strong is None or bool(p.get('strong')) == strong)]
def variant(l, what):
    q = copy.deepcopy(l)
    if what == 'car_off': [g_.update(item='ability_off') for g_ in q['geo'] if g_.get('strong')]  # 캐링턴 → 원본 지자기
    elif what == 'geo_off': q['geo'] = [g_ for g_ in q['geo'] if g_.get('strong')]  # 원본 지자기 없음
    elif what == 'spr_off': [p.update(item='ability_off') for p in P(q, 'sprite')]  # 급유 없음(중력 남음)
    elif what == 'mgr_off': [p.update(item='ability_off') for p in P(q, 'magnetar')]  # 지름길 후보
    elif what == 'ms_off': [p.update(item='ability_off') for p in q['pulsar']]  # 원본 펄서 박자
    elif what == 's_off': q['planets'] = [p for p in q['planets'] if p.get('ab')]
    return q
def wins(l, st): return lattice(l, st)[1]['res'] == 1
def idle_any(l, step=1):
    return any(sim37.run(l, [999999], [999999], L=int(L), maxf=int(L) + 1500)['res'][0] == 1 for L in range(0, PER, step))
def goodmask(o, W, Ws):  # 좋은 승리: 요정 급유 · 급유 없이는 못 이김 · 밀기 1·2 모두 필요
    return W & (o['spr'] > 0) & ~Ws & ~W[:, :, :1] & ~W[:, :, :, :, :1]
def evals(l, st=None):
    st = st or tuple(int(x) for x in os.environ.get('ST', '12,10,2,20,3').split(','))
    ax, o = lattice(l, st); W = o['res'] == 1
    if W[:, :, 0, :, 0].any() or W.sum() < 30: return None
    Ws = wins(variant(l, 'spr_off'), st)
    good = goodmask(o, W, Ws)
    s = dict(W=int(W.sum()), G=int(good.sum()), sbyp=round(float((W & Ws).sum()/W.sum()), 3))
    if s['G'] == 0: return None
    s['Lw'] = round(float(good.any(axis=(1, 2, 3, 4)).mean()), 3); s['LwA'] = round(float(W.any(axis=(1, 2, 3, 4)).mean()), 3)
    s['gf'] = round(float(good.sum()/W.sum()), 3)
    s['fuel60'] = round(float((good & (o['used'] >= 0.6)).sum()/max(good.sum(), 1)), 3)
    s['d'] = round(depth(good, st), 1); s['score'] = 0.0
    if s['d'] < float(os.environ.get('DMIN', 6)) or s['LwA'] > 0.6: return s
    Wc = wins(variant(l, 'car_off'), st); s['car'] = round(float((Wc & good).sum()/good.sum()), 3); s['car_new'] = round(float((Wc & ~W).sum()/good.sum()), 3)
    Wg = wins(variant(l, 'geo_off'), st); s['geo'] = round(float((Wg & good).sum()/good.sum()), 3)
    Wp = wins(variant(l, 'ms_off'), st); s['ms'] = round(float((Wp & good).sum()/good.sum()), 3); s['ms_new'] = round(float((Wp & ~W).sum()/good.sum()), 3)
    om = lattice(variant(l, 'mgr_off'), st)[1]; Wm = om['res'] == 1; s['idle_m'] = bool(Wm[:, :, 0, :, 0].any())
    s['mgr'] = round(float(Wm.any(axis=(1, 2, 3, 4)).mean()), 3)
    s['score'] = s['d']**2/36*np.log1p(s['G'])*min(1.0, s['Lw']/0.15)*max(0.05, 1 - 5*max(0, s['LwA'] - 0.38)) \
        * (1.1 - s['car'] + min(s['car_new'], 0.3))*(0.5 + 0.5*min(1.0, 1 - s['geo']))*(0.6 + 0.4*min(1.0, 1 - s['ms'] + s['ms_new'])) \
        * max(0.1, min(1.0, (s['mgr'] - s['LwA'])/0.1))*(0.0 if s['idle_m'] else 1.0)*(0.2 + s['fuel60'])*(1.1 - s['sbyp'])
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def objs(l): return [np.array(p['p']) for p in l['planets']] + [np.array(p['p']) for p in l['pulsar']] + [np.array(g_['p']) for g_ in l['geo']]
def far(l, p, dmin): return all(np.hypot(*(p - o_)) >= dmin for o_ in objs(l))
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def tr(l, L, A=999999, N=0, A2=999999, N2=0, maxf=1500):
    q = sim37.run(l, [A], [A + N], A2=[A2], B2=[A2 + N2], L=int(L), maxf=int(L) + maxf, trace=True)
    return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
def gen(r):
    v = U(r, 130, 200); y0 = U(r, 200, H_ - 200); va = np.radians(U(r, -15, 15))
    l = dict(ship=(90.0, round(y0, 1)), v0=(round(v*np.cos(va), 2), round(v*np.sin(va), 2)), wb=(0, 0, W_, H_), fuel=round(U(r, float(os.environ.get('F0', 0.25)), float(os.environ.get('F1', 0.4))), 2),
             margin=160.0, vmax=float(round(U(r, 380, 500))), planets=[], geo=[], pulsar=[])
    q, xy = tr(l, 0, maxf=400)
    # [1] 원본 지자기: 출발 직선 길 x 220~330 위
    ks = [k for k in range(len(xy)) if 220 < xy[k][0] < 330 and inside(xy[k], 110)]
    if not ks: F(0); return None
    k = ks[r.integers(len(ks))]; pg, _ = perp_pt(xy, k, U(r, -25, 25))
    l['geo'].append(dict(p=rd(pg), r=round(U(r, 60, 80), 1), flip=1.25, phase=round(U(r, 0, 2.5), 2)))
    # 밀기 1 표본(L 6개 × 10): 맵 안에 오래 남고 x 500을 넘는 것
    tk = int(l['fuel']*60); cand = []
    for L in r.integers(0, PER, 6):
        A = r.integers(20, 120, 10); N = r.integers(max(2, int(tk*0.7)), tk + 1, 10)
        q = sim37.run(l, L + A, L + A + N, L=int(L), maxf=int(L) + 700)
        cand += [(int(L), int(A[j]), int(N[j])) for j in range(10) if q['res'][j] in (0, 4) and q['fr'][j] - L >= 500]
    if not cand: F(1); return None
    L0, a1, N1 = cand[r.integers(len(cand))]
    q, xy = tr(l, L0, L0 + a1, N1, maxf=900); n = len(xy) - 2
    # [2] 캐링턴: 밀기 끝 뒤 길 위(x 430~720), 오래 머물게(≥ 55f)
    kk = [k for k in range(a1 + N1 + 5, min(n, a1 + N1 + 120)) if 430 < xy[k][0] < 720 and inside(xy[k], 120) and far(l, xy[k], 200)]
    if not kk: F(2); return None
    for _ in range(8):
        k = kk[r.integers(len(kk))]; pc, _ = perp_pt(xy, k, U(r, -30, 30)); rc = U(r, 80, 105)
        l2 = copy.deepcopy(l); l2['geo'].append(dict(p=rd(pc), r=round(rc, 1), flip=1.0, phase=round(U(r, 0, 1.0), 2), strong=True))
        q2, xy2 = tr(l2, L0, L0 + a1, N1, maxf=900)
        inC = np.hypot(*(xy2 - pc).T) < rc
        if inC.sum() >= 55 and len(xy2) - 2 > np.argmax(inC) + inC.sum() + 250: l = l2; xy = xy2; n = len(xy) - 2; break
    else: F(3); return None
    kx = int(np.where(np.hypot(*(xy - pc).T) < rc)[0].max())
    def put(k0, k1, o0, o1, dmin, m=60):
        ks = [k for k in range(k0, min(n, k1)) if inside(xy[k], 70)]
        if not ks: return None, None
        for _ in range(15):
            k = ks[r.integers(len(ks))]; p, _d = perp_pt(xy, k, side(r)*U(r, o0, o1))
            if inside(p, m) and far(l, p, dmin): return k, p
        return None, None
    # [3] 붉은 요정(M): 캐링턴 뒤 길 옆, 부채꼴(±40°, 영향권 안)이 길을 덮음 → 급유 + 열(과열 아님)
    for _ in range(8):
        k, p = put(kx + 10, kx + 130, 100, 175, 190)
        if p is None: continue
        to = xy[k] - p; fan = float(np.degrees(np.arctan2(to[1], to[0])))
        l2 = copy.deepcopy(l); l2['planets'].append(dict(p=rd(p), cls=1, ab='sprite', fan=round(fan, 1)))
        q2, xy2 = tr(l2, L0, L0 + a1, N1, maxf=900)
        if q2['res'][0] in (0, 4) and q2['sprite_f'][0] >= 25 and q2['peak_heat'][0] < 0.92 and len(xy2) - 2 > k + 200:
            l = l2; xy = xy2; n = len(xy) - 2; ksp = k; break
    else: F(4); return None
    # 밀기 2: 요정 뒤
    ga = int(U(r, 30, 110)); N2 = int(U(r, 15, 35)); A2 = L0 + ksp + ga; g0 = A2 - (L0 + a1 + N1)
    if g0 < 0: F(5); return None
    q, xy = tr(l, L0, L0 + a1, N1, A2, N2); n = len(xy) - 2
    if q['res'][0] not in (0, 4) or n < ksp + ga + 150: F(5); return None
    k2 = ksp + ga
    def place(obj, k0, k1, o0, o1, dmin, extra=lambda q_: True, tries=10):
        nonlocal l, xy, n
        for _ in range(tries):
            k, p = put(k0, k1, o0, o1, dmin)
            if p is None: continue
            l2 = copy.deepcopy(l)
            if obj.get('_pulsar'): l2['pulsar'].append(dict({k_: v_ for k_, v_ in obj.items() if k_ != '_pulsar'}, p=rd(p)))
            else: l2['planets'].append(dict(obj, p=rd(p)))
            q2, xy2 = tr(l2, L0, L0 + a1, N1, A2, N2)
            if q2['res'][0] in (0, 1, 4) and len(xy2) - 2 > k + 100 and extra(q2): l = l2; xy = xy2; n = len(xy) - 2; return k, p
        return None, None
    # [4] 밀리초 펄서: 밀기 2 곁
    kp, pp = place(dict(_pulsar=1, on=1.0, off=1.5, phase=round(U(r, 0, 2.5), 2), strong=True), k2, k2 + 140, 90, 170, 150)
    if pp is None: F(6); return None
    ksS, pS = place(dict(cls=0), kp + 10, kp + 160, 80, 140, 150)
    if pS is None: F(7); return None
    km, pm = place(dict(cls=0, ab='magnetar', spin=side(r), phase=round(U(r, 0, 5), 2)), ksS + 10, ksS + 200, 110, 170, 150)
    if pm is None: F(8); return None
    q, xy = tr(l, L0, L0 + a1, N1, A2, N2); n = len(xy) - 2
    if q['res'][0] not in (0, 1, 4): F(9); return None
    qs, xs = tr(variant(l, 'spr_off'), L0, L0 + a1, N1, A2, N2)  # 급유 없는 길에서 먼 Goal
    def dB(p, x_): return float(np.hypot(*(x_ - p).T).min()) if len(x_) else 1e9
    kg_ = [g for g in range(km, min(n, km + 200)) if inside(xy[g], 70) and far(l, xy[g], 100) and np.hypot(*(xy[g] - pm)) < 190 and dB(xy[g], xs) > 90]
    if not kg_: F(10); return None
    G = xy[kg_[r.integers(len(kg_))]]; l['G'] = rd(G)
    ax, o = lattice(l, (25, 12, 6, 24, 8)); W = o['res'] == 1
    if W[:, :, 0, :, 0].any() or W.sum() < 3: F(11); return None
    return l

if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, ev=0)
    while time.time() - t0 < secs:
        st['tries'] += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; t1 = time.time(); s = evals(l)
        if not s: print('none', round(time.time() - t1, 1), flush=True); continue
        st['ev'] += 1; print(s, round(time.time() - t1, 1), flush=True)
        if s['score'] > 0:
            best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't142g_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
