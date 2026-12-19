# T142i Stage 119 퍼즐 생성기(t142g_g 밀기 둘 틀): 출발 길을 가로지르는 블루 제트 빔 → 밀기 1 [L+a1, +N1)(속력 = 허리케인
#  바깥 고리에서 꺾이는 각, 반 바퀴 = 방향 뒤집힘) → 캐링턴 폭풍 → 급유선 캡슐(잡아야 밀기 2) → 밀기 2 [B1+g, +N2) →
#  초대질량 블랙홀 곁(고리 틈) → 떠다니는 암흑 성운 속 Goal. 박자 PER 360 = 고리 한 바퀴 = 급유선 period, 캐링턴 flip 1.5초(반주기 45f).
# python t142i_g.py <seed> <secs> → t142i_g_<seed>.json  (sim37, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, math, numpy as np, sim37
from scipy.ndimage import distance_transform_edt
W_, H_ = 1600, 756
PER = 360
TPER = int(os.environ.get('TPER', 120))
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def side(r): return 1 if r.random() < .5 else -1
def nmax(l): return int(np.ceil(l['fuel']*60)) + 2
N2MAX = int(os.environ.get('N2MAX', 30))
KEYS = (('res', np.int8, 'res'), ('used', np.float32, 'used'), ('cap', np.int16, 'cap_n'), ('geo', np.int16, 'geo_f'),
        ('jet', np.int16, 'jet_f'), ('got', bool, 'got'), ('fr', np.int16, 'fr'))
def axes(l, st):
    sL, sA, sN, sG, sM = st
    return (np.arange(0, PER, sL), np.arange(0, int(os.environ.get('AMAX', 120)), sA), np.arange(0, nmax(l) + 1, sN),
            np.arange(int(os.environ.get('GMIN0', 0)), int(os.environ.get('GMAX', 760)), sG), np.arange(0, N2MAX + 1, sM))
def lattice(l, st=(12, 10, 2, 20, 3), ax=None, **kw):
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
def variant(l, what):
    q = copy.deepcopy(l)
    if what == 'hu_off': [s_.update(item='ability_off') for s_ in q['storm'] if s_.get('strong')]   # 허리케인 → 원본 폭풍
    elif what == 'car_off': [g_.update(item='ability_off') for g_ in q['geo']]                       # 캐링턴 → 원본 지자기
    elif what == 'tank_off': q['turret'] = []                                                       # 급유 없음
    elif what == 'sm_down': [h.update(item='gravity_down') for h in q['smbh']]                      # 지름길 후보(초대질량 약화)
    elif what == 'sm_off': [h.update(item='ability_off') for h in q['smbh']]                        # 초대질량 → 블랙홀(고리 없음)
    elif what == 'jet_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'blue']
    elif what == 'neb_off': [c.update(item='ability_off') for c in q['clouds']]
    return q
def wins(l, st): return lattice(l, st)[1]['res'] == 1
def idle_any(l, step=1):
    return any(sim37.run(l, [999999], [999999], L=int(L), maxf=int(L) + 1500)['res'][0] == 1 for L in range(0, PER, step))
def goodmask(o, W, Wt, Wh):  # 좋은 승리: 캡슐 잡음 · 급유선 없이는 못 이김 · 허리케인 고리 없이는 못 이김 · 밀기 1·2 모두 필요
    cn = (o['cap'] > 0) & ~Wt if os.environ.get('CAPNEED') == '1' else True
    return W & cn & ~Wh & ~W[:, :, :1] & ~W[:, :, :, :, :1]
def evals(l, st=None):
    st = st or tuple(int(x) for x in os.environ.get('ST', '12,10,2,20,3').split(','))
    ax, o = lattice(l, st); W = o['res'] == 1
    if W[:, :, 0, :, 0].any() or W.sum() < 30: return None
    Wt = wins(variant(l, 'tank_off'), st); Wh = wins(variant(l, 'hu_off'), st)
    good = goodmask(o, W, Wt, Wh)
    s = dict(W=int(W.sum()), G=int(good.sum()), tbyp=round(float((W & Wt).sum()/W.sum()), 3))
    if s['G'] == 0: return None
    s['Lw'] = round(float(good.any(axis=(1, 2, 3, 4)).mean()), 3); s['LwA'] = round(float(W.any(axis=(1, 2, 3, 4)).mean()), 3)
    s['fuel60'] = round(float((good & (o['used'] >= 0.6)).sum()/max(good.sum(), 1)), 3)
    s['d'] = round(depth(good, st), 1); s['score'] = 0.0
    if s['d'] < float(os.environ.get('DMIN', 6)) or s['LwA'] > 0.75: return s
    s['hu'] = round(float((Wh & good).sum()/good.sum()), 3); s['hu_new'] = round(float((Wh & ~W).sum()/good.sum()), 3)
    Wc = wins(variant(l, 'car_off'), st); s['car'] = round(float((Wc & good).sum()/good.sum()), 3); s['car_new'] = round(float((Wc & ~W).sum()/good.sum()), 3)
    om = lattice(variant(l, 'sm_down'), st)[1]; Wm = om['res'] == 1; s['idle_m'] = bool(Wm[:, :, 0, :, 0].any())
    s['smd'] = round(float(Wm.any(axis=(1, 2, 3, 4)).mean()), 3)
    s['hbyp'] = round(float((W & Wh).sum()/W.sum()), 3)
    s['score'] = (1.1 - s['hbyp'])*s['d']**2/36*np.log1p(s['G'])*min(1.0, s['Lw']/0.15)*max(0.05, 1 - 5*max(0, s['LwA'] - 0.38)) \
        * (0.6 + 0.4*min(1.0, 1 - s['car'] + s['car_new'])) \
        * max(0.1, min(1.0, (s['smd'] - s['LwA'])/0.1))*(0.0 if s['idle_m'] else 1.0)*(0.2 + s['fuel60'])*(1.1 - s['tbyp'])
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def objs(l):
    return [np.array(p['p']) for p in l['planets']] + [np.array(g_['p']) for g_ in l['geo']] + [np.array(s_['p']) for s_ in l['storm']] \
        + [np.array(h['p']) for h in l['smbh']] + [np.array(t_['p']) for t_ in l['turret']]
def far(l, p, dmin): return all(np.hypot(*(p - o_)) >= dmin for o_ in objs(l))
FAIL = {}; GD = {}; WS = {}; WIN_ = []
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def tr(l, L, A=999999, N=0, A2=999999, N2=0, maxf=1500):
    q = sim37.run(l, [A], [A + N], A2=[A2], B2=[A2 + N2], L=int(L), maxf=int(L) + maxf, trace=True)
    return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
def heading(xy, k): m_ = len(xy) - 1; d = xy[min(k + 3, m_)] - xy[min(max(k - 3, 0), m_)]; return math.atan2(d[1], d[0])
def turned(xy, k0, k1):
    a = heading(xy, k0); b = heading(xy, k1); return abs((b - a + math.pi) % (2*math.pi) - math.pi)
def tanker(p, pt, k_abs):  # 캡슐이 길 위 점 pt에 k_abs 프레임에 닿도록(발사 = 나이 30, 몸체 18에서 3px/f)
    d = float(np.hypot(*(pt - p))); aim = math.degrees(math.atan2(pt[1] - p[1], pt[0] - p[0]))
    ffire = k_abs - int(round((d - 18.0)/180.0*60)); ph = (30 - ffire) % TPER
    return dict(p=rd(p), kind='tanker', aim=round(aim, 1), reach=round(d + 50, 1), period=TPER, phase=round(ph/60, 4))
def prefix(r):
    v = U(r, 105, 150); y0 = U(r, 520, 630); va = np.radians(U(r, -10, 3))
    l = dict(ship=(90.0, round(y0, 1)), v0=(round(v*np.cos(va), 2), round(v*np.sin(va), 2)), wb=(0, 0, W_, H_),
             fuel=0.75,
             margin=160.0, vmax=float(round(U(r, 400, 560))), planets=[], geo=[], storm=[], smbh=[], turret=[], clouds=[])
    q, xy = tr(l, 0, maxf=400)
    tk = int(l['fuel']*60); cand = []
    for L in r.integers(0, PER, 6):
        A = r.integers(10, 110, 10); N = r.integers(18, tk + 1, 10)
        q = sim37.run(l, L + A, L + A + N, L=int(L), maxf=int(L) + 500)
        cand += [(int(L), int(A[j]), int(N[j])) for j in range(10) if q['res'][j] == 0 or (q['res'][j] == 4 and q['fr'][j] - L >= 300)]
    if not cand: F(2); return None
    L0, a1, N1 = cand[r.integers(len(cand))]
    q, xy = tr(l, L0, L0 + a1, N1, maxf=900); n = len(xy) - 2
    # [2] 허리케인: 밀기 끝 뒤 길 옆 40~75(고리 88 안, 코어 밖) → 반 바퀴 넘게 꺾여 살아 나감
    kk = [k for k in range(a1 + N1 + 5, min(n, a1 + N1 + 600)) if 1100 < xy[k][0] < 1430 and inside(xy[k], 110) and far(l, xy[k], 200)]
    if not kk: F(3); return None
    for _ in range(25):
        k = kk[r.integers(len(kk))]; sd_ = side(r); ph_, _ = perp_pt(xy, k, sd_*U(r, 70, 87))
        if ph_[1] > xy[k][1]: sd_ = -sd_; ph_, _ = perp_pt(xy, k, sd_*U(r, 70, 87))
        l2 = copy.deepcopy(l); l2['storm'].append(dict(p=rd(ph_), r=40.0, strong=True, spin=sd_))
        q2, xy2 = tr(l2, L0, L0 + a1, N1, maxf=900)
        inR = np.where(np.hypot(*(xy2 - ph_).T) < 88)[0]
        if q2['res'][0] in (0, 4) and len(inR) and len(xy2) - 2 > inR.max() + 180 and turned(xy2, max(inR.min() - 4, 0), inR.max() + 4) > math.radians(135):
            # 연료 맞춤: 고리를 타고 살아 나가는 밀기 1 최소 길이 N1min(그 위 9f 이어짐) → 탱크 = N1min + 6~9f(밀기 2는 캡슐로만)
            Ns = np.arange(0, 61); fl = []
            for aa in sorted({a1, 0, 40, 80, 119}):
                qh = sim37.run(l2, np.full(61, L0 + aa), L0 + aa + Ns, L=int(L0), maxf=int(L0) + 900)
                al = (qh['res'] == 0) | ((qh['res'] == 4) & (qh['fr'] - L0 > inR.max() + 150))
                fl.append(int(np.argmax(al)) if al.any() else 99)
            okN = [m for m in range(18, 46) if m == min(fl) and al[m:m + 9].all()]
            if not okN or max(fl) - min(fl) > 3: continue
            N1m = okN[0]; l2['fuel'] = round((N1m + U(r, 6.5, 9.5))/60, 2); tk = int(l2['fuel']*60); N1 = N1m + 3
            xy2 = tr(l2, L0, L0 + a1, N1, maxf=900)[1]; inR = np.where(np.hypot(*(xy2 - ph_).T) < 88)[0]
            if not len(inR): continue
            l = l2; xy = xy2; n = len(xy) - 2; kx = int(inR.max()); leg = xy2[:int(inR.min())]; break
    else: F(4); return None
    return (l, L0, a1, N1, tk, xy, n, kx, leg, N1m)
def complete(r, pre):
    l, L0, a1, N1, tk, xy, n, kx, leg, N1m = pre; l = copy.deepcopy(l)
    def dleg(p): return float(np.hypot(*(leg - p).T).min())
    def put(k0, k1, o0, o1, dmin, m=60):
        ks = [k for k in range(k0, min(n, k1)) if inside(xy[k], 70)]
        if not ks: return None, None
        for _ in range(15):
            k = ks[r.integers(len(ks))]; p, _d = perp_pt(xy, k, side(r)*U(r, o0, o1))
            if inside(p, m) and far(l, p, dmin): return k, p
        return None, None
    # [1'] 블루 제트(S): 고리 뒤 길 옆 95~140(출발 길에서 230 밖), 빔이 돌아 나가는 길을 가로질러 밂
    ks = [k for k in range(kx + 5, min(n, kx + 90)) if inside(xy[k], 100)]
    if not ks: F(0); return None
    for _ in range(20):
        k = ks[r.integers(len(ks))]; pj, dd = perp_pt(xy, k, side(r)*U(r, 95, 140))
        if not inside(pj, 60) or dleg(pj) < 230 or not far(l, pj, 200): continue
        to = xy[k] - pj; dirj = math.degrees(math.atan2(to[1], to[0])) + U(r, -35, 35)
        l2 = copy.deepcopy(l); l2['planets'].append(dict(p=rd(pj), cls=0, ab='blue', dir=round(dirj, 1)))
        q, xy2 = tr(l2, L0, L0 + a1, N1, maxf=900)
        if (q['res'][0] == 0 or len(xy2) > kx + 150) and q["jet_f"][0] >= 3: l = l2; xy = xy2; n = len(xy) - 2; break
    else: F(1); return None
    # [3] 캐링턴: 고리 뒤 길 위(머묾 ≥ 45f)
    kk = [k for k in range(kx + 5, min(n, kx + 150)) if inside(xy[k], 80) and far(l, xy[k], 150)]
    if not kk: F(5); return None
    for _ in range(8):
        k = kk[r.integers(len(kk))]; pc, _ = perp_pt(xy, k, U(r, -30, 30)); rc = U(r, 80, 100)
        l2 = copy.deepcopy(l); l2['geo'].append(dict(p=rd(pc), r=round(rc, 1), flip=float(os.environ.get('CFLIP', 3.0)), phase=round(U(r, 0, 3.0), 2), strong=True))
        q2, xy2 = tr(l2, L0, L0 + a1, N1, maxf=900)
        inC = np.hypot(*(xy2 - pc).T) < rc
        if q2['res'][0] in (0, 4) and dleg(pc) > rc + 50 and inC.sum() >= 35 and len(xy2) - 2 > np.argmax(inC) + inC.sum() + 180: l = l2; xy = xy2; n = len(xy) - 2; break
    else: F(6); return None
    kc = int(np.where(np.hypot(*(xy - pc).T) < rc)[0].max())
    # [4] 급유선: 캐링턴 뒤 길 점에 캡슐이 그때 닿게(옆 110~200)
    for _ in range(10):
        k, p = put(kc + 10, kc + 110, 90, 180, 150)
        if p is None: continue
        if dleg(p) < 80: continue
        l2 = copy.deepcopy(l); l2['turret'].append(tanker(p, xy[k], L0 + k))
        q2, xy2 = tr(l2, L0, L0 + a1, N1, maxf=900)
        if q2['res'][0] in (0, 4) and q2['cap_n'][0] >= 1: l = l2; xy = xy2; n = len(xy) - 2; kt = k; break
    else: F(7); return None
    ga = int(U(r, 10, 60)); N2 = (tk - N1) + max(3, int(U(r, 0.4, 0.9)*0.25*tk)); A2 = L0 + kt + ga
    q, xy = tr(l, L0, L0 + a1, N1, A2, N2); n = len(xy) - 2
    if q['res'][0] not in (0, 4) or n < kt + ga + 150: F(8); return None
    k2 = kt + ga + N2
    # [5] 초대질량: 밀기 2 뒤 길 옆 190~300 — 밀기 2(캡슐 연료)가 모자라면 붙잡혀 고리·코어, 넉넉하면 빠져나감 → Goal = 빠져나간 길 위
    ks2 = [k for k in range(k2 + 5, min(n, k2 + 160)) if inside(xy[k], 70)]
    if not ks2: F(9); return None
    found = False
    for k in r.choice(ks2, min(4, len(ks2)), replace=False):
        for sd2 in (1, -1):
            for off in np.arange(110, 330, 6):
                p, _d = perp_pt(xy, int(k), sd2*off)
                if not inside(p, 60) or not far(l, p, 230) or dleg(p) < float(os.environ.get('SMLEG', 300)): continue
                l2 = copy.deepcopy(l); l2['smbh'].append(dict(p=rd(p), phase=round(U(r, 0, 180), 1)))
                for _it in range(4):  # 고리에 닿으면 그 때 그 각에 틈이 오게 위상을 맞춤
                    q2, xy2 = tr(l2, L0, L0 + a1, N1, A2, N2)
                    if q2['res'][0] != 19: break
                    fd = L0 + len(xy2) - 1; th = math.degrees(math.atan2(xy2[-1][1] - p[1], xy2[-1][0] - p[0]))
                    l2['smbh'][0]['phase'] = round((th - fd) % 360, 1)
                if q2['res'][0] not in (0, 4) or len(xy2) - 2 < int(k) + 100: continue
                if os.environ.get('DISKX', '1') == '1' and np.hypot(*(xy2 - p).T).min() > 170: continue  # 고리(180)를 지나야
                qt, xt = tr(variant(l2, 'tank_off'), L0, L0 + a1, N1, A2, N2)
                if os.environ.get('CAPNEED') == '1' and qt['res'][0] in (0, 1, 4): continue  # 캡슐 없으면 초대질량에 붙잡혀야
                qt2 = sim37.run(variant(l2, 'tank_off'), [L0 + a1], [L0 + a1 + N1m], A2=[A2 - (N1 - N1m)], B2=[A2 - (N1 - N1m) + tk], L=int(L0), maxf=int(L0) + 1500)
                if os.environ.get('CAPNEED') == '1' and qt2['res'][0] in (0, 1, 4): continue  # 바닥 밀기 1 + 남은 연료 전부여도 붙잡혀야
                l = l2; xy = xy2; n = len(xy) - 2; ps = p; found = True; break
            if found: break
        if found: break
    if not found: F(9); return None
    def dB(p, x_): return float(np.hypot(*(x_ - p).T).min()) if len(x_) else 1e9
    dmin = int(np.argmin(np.hypot(*(xy - ps).T)))
    kg_ = [g for g in range(dmin + 10, min(n, dmin + 200)) if inside(xy[g], 70) and far(l, xy[g], 130)]
    if not kg_: F(10); return None
    a = U(r, 0, 2*math.pi); tv = U(r, 20, 45); base = l; ok = None
    for gi in r.permutation(len(kg_))[:int(os.environ.get('GTRY', 8))]:
        G = xy[kg_[gi]]; l = copy.deepcopy(base); l['G'] = rd(G)
        l['clouds'].append(dict(p=rd(G + np.array([math.cos(a), math.sin(a)])*U(r, 0, 20)), r=round(U(r, 55, 70), 1), strong=True,
                                travel=(round(math.cos(a + 1.3)*tv, 1), round(math.sin(a + 1.3)*tv, 1)), phase=round(U(r, 0, 5), 2)))
        g0 = A2 - (L0 + a1 + N1)
        lax = (np.arange(max(L0 - 9, 0), L0 + 10, 3), np.arange(max(a1 - 9, 0), a1 + 10, 3), np.arange(max(N1 - 3, 0), N1 + 3), np.arange(max(g0 - 12, 0), g0 + 13, 4), np.arange(max(N2 - 6, 0), N2 + 7, 2))
        ax, o = lattice(l, ax=lax); W = o['res'] == 1
        Wt = lattice(variant(l, 'tank_off'), ax=lax)[1]['res'] == 1; Wh = lattice(variant(l, 'hu_off'), ax=lax)[1]['res'] == 1
        gd = W & ~Wh & (((o['cap'] > 0) & ~Wt) if os.environ.get('CAPNEED') == '1' else True); k_ = int(gd.sum())
        if os.environ.get('DUMP') and W.any(): json.dump(dict(l=l, s=[int(L0), int(a1), int(N1), int(A2), int(N2)]), open(os.environ['DUMP'], 'w'), default=float)
        WS[(int(W.sum()) > 0, int((W & ~Wh).sum()) > 0, k_ > 0)] = WS.get((int(W.sum()) > 0, int((W & ~Wh).sum()) > 0, k_ > 0), 0) + 1
        GD[min(k_//20, 6)] = GD.get(min(k_//20, 6), 0) + 1
        if k_ < int(os.environ.get('GMIN', 60)): continue
        n2ax = (np.arange(0, PER, 6), np.arange(0, 120, 8), np.arange(0, nmax(l) + 1, 2), np.array([0]), np.array([0]))
        if (lattice(l, ax=n2ax)[1]['res'] == 1).any(axis=(1, 2, 3, 4)).mean() > float(os.environ.get('N2W', 0.12)): GD[9] = GD.get(9, 0) + 1; continue  # 밀기 2 없이 이기는 L ≤ 12%
        cst = (12, 15, 3, 30, 4); _, co = lattice(l, cst); cw = co['res'] == 1
        cg = goodmask(co, cw, wins(variant(l, 'tank_off'), cst), wins(variant(l, 'hu_off'), cst))
        WIN_.append((round(float(cg.any(axis=(1, 2, 3, 4)).mean()), 2), round(float(cw.any(axis=(1, 2, 3, 4)).mean()), 2)))
        if not cg.any() or cg.any(axis=(1, 2, 3, 4)).mean() > float(os.environ.get('LWMAX', 0.45)) or cw.any(axis=(1, 2, 3, 4)).mean() > float(os.environ.get('LWAMAX', 0.8)): GD[8] = GD.get(8, 0) + 1; continue
        if not idle_any(l, 3): ok = l; break
    if ok is None: F(11); return None
    l = ok
    return l

if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, ev=0); pre = None; allv = []; gens = []
    while time.time() - t0 < secs:
        st['tries'] += 1
        if st['tries'] % int(os.environ.get('REUSE', 12)) == 1 or pre is None: pre = prefix(r)
        if pre is None: continue
        l = complete(r, pre)
        if not l: continue
        st['gen'] += 1; t1 = time.time(); gens.append(l); json.dump(gens[-30:], open(f't142i_g_{seed}_gen.json', 'w'), default=float); s = evals(l)
        if not s: print('none', round(time.time() - t1, 1), flush=True); continue
        st['ev'] += 1; print(s, round(time.time() - t1, 1), flush=True)
        allv.append((s, l)); json.dump(allv[-40:], open(f't142i_g_{seed}_all.json', 'w'), default=float)
        if s['score'] > 0:
            best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't142i_g_{seed}.json', 'w'), default=float)
    print(FAIL, GD, WS, WIN_); print(st, 'sec', round(time.time() - t0))

def gen(r):
    pre = prefix(r)
    return complete(r, pre) if pre else None
