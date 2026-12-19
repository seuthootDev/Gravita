# T142f Stage 116 퍼즐 생성기(t142a_g 틀): 반복 FRB 곁 출발(몇 번째 겹에 실리나 = L) → 은하수 길 입구 → 길 → 출구 뒤
#  밀기 하나(시작 a = 출구 프레임 뒤, 길이 N) — 봉인탄 포대가 출구 뒤 길을 가로지름 → 행성 M · 원본 FRB 곁 → 액체질소 가장자리 → Goal.
#  박자 = FRB 180f · 포대 180f → L 0..179.
# python t142f_g.py <seed> <secs> → t142f_g_<seed>.json  (sim37, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, numpy as np, sim37
from scipy.ndimage import distance_transform_edt
W_, H_ = 1600, 756
PER = 180
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def nmax(l): return int(np.ceil(l['fuel']*60)) + 2
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def side(r): return 1 if r.random() < .5 else -1
KEYS = (('res', np.int8, 'res'), ('used', np.float32, 'used'), ('board', np.int16, 'board_f'), ('frost', np.int16, 'frost_f'),
        ('got', bool, 'got'), ('fr', np.int16, 'fr'), ('seal', np.int8, 'seal_n'), ('frb', np.int8, 'frb_n'))
def exits(l, LS, **kw):  # 밀기 없이 L마다 출구 프레임(-1 = 길 못 탐)
    q = [sim37.run(l, [999999], [999999], L=int(L), maxf=int(L) + 700, **kw) for L in LS]
    return np.array([int(x['exit_f'][0]) for x in q]), np.array([int(x['res'][0]) for x in q])
def lattice(l, st=(6, 6, 3), amax=None, **kw):
    sL, sA, sN = st; amax = amax or int(os.environ.get('AMAX', 200))
    LS = np.arange(0, PER, sL); AS = np.arange(0, amax, sA); NS = np.arange(0, nmax(l) + 1, sN)
    g = np.meshgrid(AS, NS, indexing='ij'); a, nn = (x.ravel() for x in g); sh = (len(LS), len(AS), len(NS))
    out = {k: np.zeros(sh, t) for k, t, _ in KEYS}; out['res'][:] = -1
    ex, _ = exits(l, LS, **kw)
    for i, L in enumerate(LS):
        base = ex[i] if ex[i] >= 0 else int(L)  # 길을 못 타면 출발 뒤 기준
        A = base + a; B = A + nn
        q = sim37.run(l, A, B, L=int(L), maxf=int(L) + 1400, **kw)
        for k, t, s in KEYS: out[k][i] = np.asarray(q[s]).reshape(sh[1:])
    return (LS, AS, NS), out, ex
def depth(M, st):
    if not M.any(): return 0.0
    M = np.pad(M, ((0, 0), (0, 0), (0, 1)))
    return float(distance_transform_edt(M, sampling=st).max())
def variant(l, what):
    q = copy.deepcopy(l)
    if what == 'rep_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'frb' and p.get('strong')]
    elif what == 'ln2_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'ice']
    elif what == 'tu_off': q['turret'] = []
    elif what == 'frb0_off': q['planets'] = [p for p in q['planets'] if not (p.get('ab') == 'frb' and not p.get('strong'))]
    elif what == 'm_off': q['planets'] = [p for p in q['planets'] if p.get('ab') or p.get('cls') != 1]
    return q
def idle_any(l, step=1):
    for L in range(0, PER, step):
        if sim37.run(l, [999999], [999999], L=L, maxf=L + 1400)['res'][0] == 1: return True
    return False
def wins(l, st):
    return lattice(l, st)[1]['res'] == 1
def evals(l, st=None):
    st = st or tuple(int(x) for x in os.environ.get('ST', '6,6,3').split(','))
    ax, o, ex = lattice(l, st); W = o['res'] == 1
    if W[:, :, 0].any() or W.sum() < 20: return None
    good = W & (o['board'] >= 0) & (o['frost'] > 0) & ~W[:, :, :1]
    s = dict(W=int(W.sum()), G=int(good.sum()))
    if s['G'] == 0: return None
    s['Lw'] = round(float(W.any(axis=(1, 2)).mean()), 3)  # 창 = 아무 승리
    s['NB'] = int((W & (o['board'] < 0)).sum())
    s['gf'] = round(float(good.sum()/W.sum()), 3)
    s['d'] = round(depth(good, st), 1)
    s['score'] = 0.0
    if s['d'] < float(os.environ.get('DMIN', 6)) or s['Lw'] > 0.5: return s
    Wr = wins(variant(l, 'rep_off'), st); s['rep'] = round(float(Wr.any(axis=(1, 2)).mean()), 3); s['idle_r'] = bool(Wr[:, :, 0].any())
    Wi = wins(variant(l, 'ln2_off'), st); s['idle_i'] = bool(Wi[:, :, 0].any()); s['ln2'] = round(float((Wi & good).sum()/good.sum()), 3)  # 원본 얼음이어도 이기는 몫(작을수록 좋음)
    Wt = wins(variant(l, 'tu_off'), st); s['tu_new'] = round(float((Wt & ~W).sum()/max(W.sum(), 1)), 3)  # 포대가 막은 승리 몫
    Wf = wins(variant(l, 'frb0_off'), st); s['frb0'] = round(float((Wf != W).sum()/max(W.sum(), 1)), 3)
    s['score'] = s['d']**2/36*np.log1p(s['G'])*min(1.0, s['Lw']/0.15)*max(0.05, 1 - 5*max(0, s['Lw'] - 0.38)) \
        * max(0.1, min(1.0, (s['rep'] - s['Lw'])/0.15))*(0.3 + min(1 - s['ln2'], 0.7))*(0.3 + min(s['tu_new']*3, 0.7)) \
        * (0.6 + min(s['frb0'], 0.4))*(0.0 if s['idle_r'] else 1.0)*(0.3 if s['idle_i'] else 1.0)*(1.0 if s['NB'] == 0 else 0.1)
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def objs(l): return [np.array(p['p']) for p in l['planets']] + [np.array(t['p']) for t in l.get('turret', [])]
def far(l, p, dmin): return all(np.hypot(*(p - o_)) >= dmin for o_ in objs(l))
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def tr(l, L, A=999999, N=0, maxf=None):
    q = sim37.run(l, [A], [A + N], L=int(L), maxf=maxf or int(L) + 1200, trace=True)
    return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
def layer(q, xy, L, pf, phase=0.0):  # 처음 민 파면의 겹 번호(0·1·2, -1 = 안 밂)
    f = int(q['frb_f'][0])
    if f < 0 or f - L >= len(xy): return -1
    d = float(np.hypot(*(xy[f - L] - pf))); k = int(round((d - 40)/4)); gs = (f + int(round(phase*60)) - k) % 180
    return int(gs//30) if gs < 90 else -2
def gen(r):
    v = U(r, 110, 170); y0 = U(r, 200, H_ - 200); va = np.radians(U(r, -30, 30))
    l = dict(ship=(round(U(r, 150, 230), 1), round(y0, 1)), v0=(round(v*np.cos(va), 2), round(v*np.sin(va), 2)), wb=(0, 0, W_, H_), fuel=round(U(r, 0.3, 0.55), 2),
             margin=160.0, vmax=float(round(U(r, 260, 360))), planets=[], rail=[], turret=[])
    # [1] 반복 FRB(S): 출발점 뒤-옆 70~130 → 파면이 앞-옆으로 밂
    ang = va + np.pi + side(r)*np.radians(U(r, 35, 85)); d0 = U(r, 110, 170)
    pf = np.array(l['ship']) + d0*np.array([np.cos(ang), np.sin(ang)])
    if not inside(pf, 45): F(0); return None
    l['planets'].append(dict(p=rd(pf), cls=0, ab='frb', strong=True, phase=0.0))
    LS = np.arange(0, PER, 3); trs = []; ns = []; lays = []
    for L in LS:
        q, xy = tr(l, L, maxf=int(L) + 260); trs.append(xy); ns.append(int(q['frb_n'][0])); lays.append(layer(q, xy, L, pf))
    ns = np.array(ns); lays = np.array(lays)
    cand = [i for i in range(len(LS)) if lays[i] == 2 and len(trs[i]) > 120]  # 셋째 겹이 처음 미는 L(제목)
    if not cand: F(1); return None
    i0 = cand[r.integers(len(cand))]; xy0 = trs[i0]
    ks = [k for k in range(25, min(len(xy0), 220)) if inside(xy0[k], 100) and np.hypot(*(xy0[k] - pf)) > 150 and xy0[k][0] < 900]
    if not ks: F(2); return None
    for _ in range(12):
        k = ks[r.integers(len(ks))]; gp = xy0[k]
        hit = np.array([len(t) > 0 and np.hypot(*(t - gp).T).min() < 36 for t in trs])
        if 0.12 <= hit.mean() <= 0.36: break
    else: F(3); return None
    # [2] 은하수 길: 입구 → 두 굽이(각 130~220) — 오른쪽으로
    d = xy0[min(k + 2, len(xy0) - 1)] - xy0[k - 2]
    for _ in range(25):
        th = np.arctan2(d[1], d[0]) + side(r)*np.radians(U(r, 10, 80)); pts = [gp]
        for _ in range(2):
            th = th + side(r)*np.radians(U(r, 15, 70)); pts.append(pts[-1] + U(r, 130, 220)*np.array([np.cos(th), np.sin(th)]))
        de = (pts[-1] - pts[-2])/np.hypot(*(pts[-1] - pts[-2]))
        if all(inside(p, 80) for p in pts) and np.hypot(*(pts[-1] - gp)) >= 150 and pts[-1][0] <= 1000 \
           and all(inside(pts[-1] + t*de, 60) for t in range(0, int(os.environ.get('RAY', 550)), 25)): break
    else: F(4); return None
    l['rail'] = [dict(pts=[rd(p) for p in pts])]
    L0 = int(LS[i0])
    q, xy = tr(l, L0, maxf=L0 + 900)
    if q['exit_f'][0] < 0: F(5); return None
    ef = int(q['exit_f'][0]) - L0; n = len(xy) - 2
    if ef + 6 >= len(xy) or np.hypot(*(xy[ef + 6] - xy[ef]))*10 < float(os.environ.get('VEX', 150)): F(5); return None
    tk = int(l['fuel']*60); a = int(U(r, 5, 50)); N = int(U(r, 0.55, 1.0)*tk)
    q, xy = tr(l, L0, L0 + ef + a, N, maxf=L0 + 1300); n = len(xy) - 2
    def put(k0, k1, o0, o1, dmin, m=60):
        ks = [k for k in range(k0, min(n, k1)) if inside(xy[k], 70)]
        if not ks:
            F('noks'); return None, None
        for _ in range(15):
            k = ks[r.integers(len(ks))]; p, _d = perp_pt(xy, k, side(r)*U(r, o0, o1))
            if inside(p, m) and far(l, p, dmin) and np.hypot(*(np.array(pts) - p).T).min() > 120: return k, p
            if os.environ.get('DBG'): FAIL[('put', inside(p, m), far(l, p, dmin), bool(np.hypot(*(np.array(pts) - p).T).min() > 120))] = FAIL.get(('put', inside(p, m), far(l, p, dmin), bool(np.hypot(*(np.array(pts) - p).T).min() > 120)), 0) + 1
        return None, None
    def place(obj, k0, k1, o0, o1, dmin, extra=lambda q_: True, tries=10):
        nonlocal l, xy, n
        for _ in range(tries):
            k, p = put(k0, k1, o0, o1, dmin)
            if p is None:
                if os.environ.get('DBG') and obj.get('ab') == 'ice': print('ICE none', k0, n)
                continue
            l2 = copy.deepcopy(l); l2['planets'].append(dict(obj, p=rd(p)))
            q2, xy2 = tr(l2, L0, L0 + ef + a, N, maxf=L0 + 1300)
            if os.environ.get('DBG') and obj.get('ab') == 'ice': print('ICE', int(q2['res'][0]), len(xy2) - 2, k, int(q2['frost_f'][0]))
            okin = sum(1 for kk_ in range(k + 15, min(len(xy2), k + 200)) if inside(xy2[kk_], 80)) >= int(os.environ.get('KIN', 100))
            if q2['res'][0] in (0, 1, 4) and okin and extra(q2): l = l2; xy = xy2; n = len(xy) - 2; return k
        return None
    if os.environ.get('DBG'): print('EX', ef, a, N, n, len(xy), int(q['res'][0]), rd(xy[ef]), rd(xy[min(n, ef + a + 10)]), rd(xy[min(n, ef + a + 80)]), rd(xy[-1]))
    # [3] 액체질소(S): 출구 뒤 길이 서리 가장자리(영역 130)를 지나게
    kl = place(dict(cls=0, ab='ice', strong=True), ef + a + 10, ef + a + 160, 128, 178, 150, lambda q_: q_['frost_f'][0] > 3)
    if kl is None: F(10); return None
    # 행성 M: 그 뒤 길 옆(새총)
    km = place(dict(cls=1), kl + 10, kl + 200, 130, 210, 170, lambda q_: q_['frost_f'][0] > 3)
    if km is None: F(7); return None
    # 원본 FRB(S): 출구 뒤 길 옆(같은 화면, 한 겹)
    kf = place(dict(cls=0, ab='frb', phase=round(U(r, 0, 3), 2)), ef + a, km + 120, 100, 170, 150, lambda q_: q_['frb_n'][0] >= 1 and q_['frost_f'][0] > 3)
    if kf is None: F(9); return None
    kl = max(km, kf)
    qb, xb = tr(l, L0, maxf=L0 + 1300)  # 밀기 없는 길
    qi, xi = tr(variant(l, 'ln2_off'), L0, L0 + ef + a, N, maxf=L0 + 1300)  # 원본 얼음 길
    def dB(p, x_): return float(np.hypot(*(x_ - p).T).min()) if len(x_) else 1e9
    kg_ = [g for g in range(kl + 20, min(n, kl + 220)) if inside(xy[g], 70) and far(l, xy[g], 110)
           and dB(xy[g], xb) > 90 and dB(xy[g], xi) > 45]
    if not kg_: F(11); return None
    G = xy[kg_[r.integers(len(kg_))]]; l['G'] = rd(G)
    # 봉인탄 포대: 출구 뒤 ~ 행성 M 앞 길을 옆에서 가로지름(주기 180f)
    kk = [k_ for k_ in range(ef + 5, min(n, ef + a + 60)) if inside(xy[k_], 70)]
    if not kk: F(12); return None
    for _ in range(10):
        k_ = kk[r.integers(len(kk))]; pt_, _d = perp_pt(xy, k_, side(r)*U(r, 110, 220))
        if not (inside(pt_, 40) and far(l, pt_, 110) and dB(pt_, xy) > 100 and dB(pt_, xb) > 60): continue
        to = xy[k_] - pt_; aim = float(np.degrees(np.arctan2(to[1], to[0])))
        l['turret'] = [dict(p=rd(pt_), kind='shell', aim=round(aim, 1), reach=round(float(np.hypot(*to)) + U(r, 40, 120), 1),
                            period=PER, phase=round(U(r, 0, 3), 2))]
        break
    else: F(13); return None
    ax, o, ex = lattice(l, (12, 12, 6)); W = o['res'] == 1
    if W[:, :, 0].any() or W.sum() < 3: F(14); return None
    return l

if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, ev=0)
    while time.time() - t0 < secs:
        st['tries'] += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; s = evals(l)
        if not s: print('none', flush=True); continue
        st['ev'] += 1; print(s, flush=True)
        if s['score'] > 0:
            best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't142f_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
