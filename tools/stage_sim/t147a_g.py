# T147a Stage 121 퍼즐 생성기(t142a_g 틀): 빙결탄 포대 + 소행성 흐름이 출발 길을 가로지름(박자 240f) → 밀기 1 →
#  강화 블루 빔이 실어 감 → 행성 M 곁 → 충전 정거장 급유 → 밀기 2 → 원본 블루 빔 → 액체질소 서리 가장자리 → Goal.
#  밀기 1 [L+A1, L+A1+N1), 밀기 2 [L+A1+N1+G, +N2).
# python t147a_g.py <seed> <secs> → t147a_g_<seed>.json  (sim40, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, numpy as np, sim40
from scipy.ndimage import distance_transform_edt
W_, H_ = 1600, 756
PER = int(os.environ.get("PER", 240))
MAXF = int(os.environ.get("MAXF", 1500))
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def nmax(l): return int(np.ceil(l['fuel']*60)) + 2
KEYS = (('res', np.int8, 'res'), ('used', np.float32, 'used'), ('jet', np.int16, 'jet_f'), ('ch', np.int16, 'charge_f'),
        ('frost', np.int16, 'frost_f'), ('frz', np.int8, 'frz_n'), ('got', bool, 'got'), ('fr', np.int16, 'fr'))
def axes(l, st):
    sL, sA, sN, sG, sM = st
    return (np.arange(0, PER, sL), np.arange(0, int(os.environ.get('AMAX', 120)), sA), np.arange(0, nmax(l) + 1, sN),
            np.arange(0, int(os.environ.get('GMAX', 300)), sG), np.arange(0, int(np.ceil(l['fuel']*60*0.6)) + 2, sM))
def lattice(l, st=(10, 6, 4, 12, 3), **kw):
    ax = axes(l, st); LS = ax[0]
    g = np.meshgrid(*ax[1:], indexing='ij'); a1, n1, gg, n2 = (x.ravel() for x in g); sh = tuple(len(x) for x in ax)
    out = {k: np.zeros(sh, t) for k, t, _ in KEYS}
    for i, L in enumerate(LS):
        A = L + a1; B = A + n1; A2 = B + gg; B2 = A2 + n2
        q = sim40.run(l, A, B, A2=A2, B2=B2, L=int(L), maxf=int(L) + MAXF, **kw)
        for k, t, s in KEYS: out[k][i] = np.asarray(q[s]).reshape(sh[1:])
    return ax, out
def depth(M, st):
    if not M.any(): return 0.0
    M = np.pad(M, ((0, 0),)*4 + ((0, 1),))
    return float(distance_transform_edt(M, sampling=st).max())
def goodmask(o, W):  # 좋은 승리: 빔 · 급유 · 서리 거침
    return W & (o['jet'] > 0) & (o['ch'] >= 0) & (o['frost'] > 0)
def variant(l, what):
    q = copy.deepcopy(l)
    if what == 'sblue_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'blue' and p.get('strong')]
    elif what == 'blue_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'blue' and not p.get('strong')]
    elif what == 'ln2_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'ice']
    elif what == 'tu_off': [t.update(item='ability_off') for t in q['turret']]
    elif what == 'pm_down': [p.update(item='gravity_down') for p in q['planets'] if not p.get('ab')]
    elif what == 'no_ch': q['charger'] = []
    return q
def item_variants(l):  # 방치 검사 대상: 아이템 하나씩(무효·약화·제거)
    out = []
    for i, p in enumerate(l['planets']):
        for it in (('ability_off', 'gravity_down', 'gravity_off') if p.get('ab') else ('gravity_down', 'gravity_off')):
            q = copy.deepcopy(l); q['planets'][i]['item'] = it; out.append((f'p{i}:{it}', q))
    for i in range(len(l['turret'])):
        q = copy.deepcopy(l); q['turret'][i]['item'] = 'ability_off'; out.append((f't{i}:ability_off', q))
    return out
def idle_wins(l, step=1):
    Ls = np.arange(0, PER, step); n = 0
    for L in Ls: n += int(sim40.run(l, [L], [L], L=int(L), maxf=int(L) + MAXF)['res'][0] == 1)
    return n
def idle_any(l, step=1):
    return any(sim40.run(l, [L], [L], L=int(L), maxf=int(L) + MAXF)['res'][0] == 1 for L in range(0, PER, step))
def evals(l, st=None):
    st = st or tuple(int(x) for x in os.environ.get('ST', '10,6,4,12,3').split(','))
    ax, o = lattice(l, st); W = o['res'] == 1
    if W[:, :, 0, :, 0].any() or W.sum() < 30: return None
    W2 = lattice(variant(l, 'no_ch'), st)[1]['res'] == 1
    good = goodmask(o, W) & ~W[:, :, :, :, :1] & ~W[:, :, :1] & ~W2
    s = dict(W=int(W.sum()), G=int(good.sum()), chbyp=round(float((W & W2).sum()/W.sum()), 3))
    if s['G'] == 0: return None
    s['Lw'] = round(float(good.any(axis=(1, 2, 3, 4)).mean()), 3)
    s['Wl'] = round(float(W.any(axis=(1, 2, 3, 4)).mean()), 3)
    s['fuel60'] = round(float((good & (o['used'] >= 0.6)).sum()/max(good.sum(), 1)), 3)
    s['d'] = round(depth(good, st), 1)
    s['sb'] = s['tu'] = s['ln2'] = s['bl'] = -1.0
    if s['d'] >= float(os.environ.get('DMIN', 6)):
        Ws = lattice(variant(l, 'sblue_off'), st)[1]['res'] == 1
        s['sb'] = round(float((Ws & good).sum()/good.sum()), 3)  # 원본 블루면 남는 좋은 승리(작을수록 강화가 판단)
        Wb = lattice(variant(l, 'blue_off'), st)[1]['res'] == 1
        s['bl'] = round(float((Wb & good).sum()/good.sum()), 3)
        W4 = lattice(variant(l, 'ln2_off'), st)[1]['res'] == 1
        s['ln2'] = round(float((W4 & good).sum()/good.sum()), 3); s['ln2_new'] = round(float((W4 & ~W).sum()/good.sum()), 3)
        o3 = lattice(variant(l, 'tu_off'), st)[1]; W3 = o3['res'] == 1
        s['idle_t'] = bool(W3[:, :, 0, :, 0].any())
        s['tu'] = round(float(goodmask(o3, W3).any(axis=(1, 2, 3, 4)).mean()), 3)
    s['score'] = 0.0
    if s['sb'] >= 0:
        s['score'] = s['d']**2/36 * np.log1p(s['G']) * (1.1 - s['chbyp']) * min(1.0, s['Lw']/0.15) \
            * max(0.05, 1 - 5*max(0, s['Lw'] - 0.38)) * max(0.1, min(1.0, (s['tu'] - s['Lw'])/0.1)) \
            * (1.15 - s['sb']) * (1.15 - s['bl']) * (0.3 + min(abs(1 - s['ln2']) + s['ln2_new'], 0.7)) \
            * (0.2 + s['fuel60']) * (0.0 if s.get('idle_t') else 1.0)
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def objs(l): return [np.array(p['p']) for p in l['planets']] + [np.array(c) for c in l['charger']] + [np.array(t['p']) for t in l['turret']]
def far(l, p, dmin): return all(np.hypot(*(p - o_)) >= dmin for o_ in objs(l))
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def side(r): return 1 if r.random() < .5 else -1
def tr(l, A, N, A2=0, N2=0, maxf=MAXF):
    q = sim40.run(l, [A], [A + N], A2=[A2], B2=[A2 + N2], L=0, maxf=maxf, trace=True)
    return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
def jet_at(l, xy, k, off0, off1, strong, r):
    pj, d = perp_pt(xy, k, side(r)*U(r, off0, off1))
    to = xy[k] - pj; ang = np.degrees(np.arctan2(to[1], to[0])); fw = np.degrees(np.arctan2(d[1], d[0]))
    dd = ((fw - ang + 180) % 360) - 180; jd = ang + np.sign(dd)*U(r, 15, 55)
    p = dict(p=(round(float(pj[0]), 1), round(float(pj[1]), 1)), cls=0, ab='blue', dir=round(float(jd), 1))
    if strong: p['strong'] = True
    return p, pj
def stream(x0, k, r, W, H):  # 출발 길 점 k를 세로로 가로지르는 소행성 흐름(간격 4초, 시작·끝 맵 밖 + 24)
    p_, d_ = perp_pt(x0, int(k), 0.0); u = np.array([-d_[1], d_[0]])*side(r); sp = U(r, 45, 85)
    def exitd(p, u):  # p에서 u 방향 맵 밖 + 24까지 거리
        ts = []
        for i, lim in ((0, (-24, W + 24)), (1, (-24, H + 24))):
            if abs(u[i]) > 1e-9: ts += [(lim[0] - p[i])/u[i], (lim[1] - p[i])/u[i]]
        return min(t for t in ts if t > 0)
    back = exitd(p_, -u); fwd = exitd(p_, u); tot = back + fwd
    SPc = float(os.environ.get('SP', 2.0)); n = int(np.ceil(tot/(sp*SPc))); per = SPc*n
    start = p_ - u*back; phi = U(r, 0, SPc)
    return [dict(p=(round(float(start[0]), 1), round(float(start[1]), 1)), v=(round(float(u[0]*sp), 1), round(float(u[1]*sp), 1)),
                 phase=round((phi + SPc*i) % per, 4), period=per) for i in range(n)]
def gen(r):
    v = U(r, 120, 180); y0 = U(r, 170, H_ - 170); va = np.radians(U(r, -15, 15))
    l = dict(ship=(90.0, round(y0, 1)), v0=(round(v*np.cos(va), 2), round(v*np.sin(va), 2)), wb=(0, 0, W_, H_), fuel=round(U(r, 0.35, 0.6), 2),
             margin=160.0, vmax=float(os.environ.get('VMAX', 500)), planets=[], charger=[], ast=[], turret=[])
    q, xy = tr(l, 0, 0, maxf=500)
    # [2] 강화 블루 제트(S): 직선 길 x 400~620 옆 70~120
    ks = [k for k in range(len(xy)) if 400 < xy[k][0] < 620 and inside(xy[k], 100)]
    if not ks: F(0); return None
    sj, pj = jet_at(l, xy, ks[r.integers(len(ks))], 70, 120, True, r); l['planets'].append(sj)
    # 밀기 1 표본(덜 밀기): 빔을 지나고 오래 사는 것
    tk = int(l['fuel']*60); A = r.integers(0, 110, 80); N = r.integers(int(tk*0.3), int(tk*0.8) + 1, 80)
    q = sim40.run(l, A, A + N, L=0, maxf=800)
    ok = [j for j in range(80) if q['jet_f'][j] >= 6 and q['res'][j] in (0, 4) and q['fr'][j] >= 220]
    if not ok: F(1); return None
    j = ok[r.integers(len(ok))]; A1, N1 = int(A[j]), int(N[j])
    q, xy = tr(l, A1, N1, maxf=1000); n = len(xy) - 2
    kj = int(np.argmin(np.hypot(*(xy - pj).T)))
    def put(k0, k1, o0, o1, dmin, m=60):
        ks = [k for k in range(k0, min(n, k1)) if inside(xy[k], 70)]
        if not ks: return None, None
        for _ in range(15):
            k = ks[r.integers(len(ks))]; p, _d = perp_pt(xy, k, side(r)*U(r, o0, o1))
            if inside(p, m) and far(l, p, dmin): return k, p
        return None, None
    # [2] 행성 M: 빔 끝 뒤 길 옆 75~120(빔이 실어 준 길이 M에 꺾임)
    km, pm = put(kj + 15, kj + 90, float(os.environ.get('MO0', 75)), float(os.environ.get('MO1', 120)), 180)
    if pm is None: F(2); return None
    l['planets'].append(dict(p=(round(float(pm[0]), 1), round(float(pm[1]), 1)), cls=1))
    q, xy = tr(l, A1, N1, maxf=1000); n = len(xy) - 2
    if q['res'][0] not in (0, 1, 4) or n < km + 80: F(3); return None
    # [3] 정거장: M 뒤 길 위
    kc_ = [k for k in range(km + 25, min(n, km + 130)) if inside(xy[k], 80) and far(l, xy[k], 120)]
    if not kc_: F(4); return None
    kc = kc_[r.integers(len(kc_))]; l['charger'] = [(round(float(xy[kc][0]), 1), round(float(xy[kc][1]), 1))]
    tk = int(l['fuel']*60); N2 = max(4, (tk - N1) + int(U(r, 0.5, 1.0)*tk*0.3)); A2 = kc + int(U(r, 3, 50))
    q, xy = tr(l, A1, N1, A2, N2, maxf=MAXF); n = len(xy) - 2
    if q['charge_f'][0] < 0 or q['res'][0] not in (0, 1, 4) or n < A2 + 120: F(5); return None
    # [3] 원본 블루: 밀기 2 뒤 길 옆
    ks = [k for k in range(A2 + N2 + 5, min(n, A2 + N2 + 80)) if inside(xy[k], 100) and far(l, xy[k], 170)]
    if not ks: F(6); return None
    kb = ks[r.integers(len(ks))]; bj, pb = jet_at(l, xy, kb, 60, 100, False, r)
    if not far(l, pb, 170) or not inside(pb, 60): F(6); return None
    l['planets'].append(bj)
    q, xy = tr(l, A1, N1, A2, N2, maxf=MAXF); n = len(xy) - 2
    if q['res'][0] not in (0, 1, 4) or n < kb + 100: F(7); return None
    # [3] 액체질소(M): 빔 뒤 길 옆 → 서리 가장자리
    for _ in range(6):
        kl, pl = put(kb + 15, kb + 110, float(os.environ.get('LO0', 120)), float(os.environ.get('LO1', 175)), 170)
        if pl is None: continue
        l2 = copy.deepcopy(l); l2['planets'].append(dict(p=(round(float(pl[0]), 1), round(float(pl[1]), 1)), cls=1, ab='ice', strong=True))
        q2, xy2 = tr(l2, A1, N1, A2, N2, maxf=MAXF)
        if q2['res'][0] in (0, 1, 4) and q2['frost_f'][0] > 3 and len(xy2) > kl + 60: l = l2; xy = xy2; n = len(xy) - 2; break
    else: F(8); return None
    qb, xb = tr(l, A1, N1, A2, max(0, tk - N1), maxf=MAXF)  # 정거장 없이 낼 수 있는 밀기 2 → 그 길에서 먼 Goal만
    def dB(p): return float(np.hypot(*(xb - p).T).min())
    kg_ = [g for g in range(kl + int(os.environ.get('GK0', 15)), min(n, kl + int(os.environ.get('GK1', 260)))) if inside(xy[g], 70) and far(l, xy[g], 110) and dB(xy[g]) > float(os.environ.get('GB', 90))]
    if not kg_: F(9); return None
    # 견고 거르기: 네 조작을 ±3·±6 흔든 16 길 중 Goal 후보 30px 안을 지나는 수가 가장 많은 자리
    P = []
    for k_ in range(4):
        for dd in tuple(int(x) for x in os.environ.get("PD", "-6,-3,3,6").split(",")):
            v_ = [A1, N1, A2 - A1 - N1, N2]; v_[k_] += dd; P.append(v_)
    P = np.array(P); Aa = P[:, 0]; Bb = Aa + P[:, 1]; A2a = Bb + P[:, 2]; B2a = A2a + np.maximum(P[:, 3], 0)
    qp = sim40.run(l, Aa, Bb, A2=A2a, B2=B2a, L=0, maxf=MAXF, trace=True)
    TX = np.array([t[0] for t in qp['tr']]); TY = np.array([t[1] for t in qp['tr']])  # (frames, 16)
    cnt = [int((np.hypot(TX - xy[g][0], TY - xy[g][1]).min(axis=0) < 30).sum()) for g in kg_]
    best_ = int(np.max(cnt)); gb_ = kg_[int(np.argmax(cnt))]; dd_ = np.hypot(TX - xy[gb_][0], TY - xy[gb_][1]).min(axis=0) < 30; print("pc", best_, dd_.reshape(4, 4).sum(1).tolist(), flush=True)
    if best_ < int(os.environ.get('PMIN', 14)): F(13); return None
    gs = [g for g, c in zip(kg_, cnt) if c == best_]
    G = xy[gs[r.integers(len(gs))]]; l['G'] = (round(float(G[0]), 1), round(float(G[1]), 1))
    # [1] 빙결탄 포대 + 소행성 흐름: 출발 직선 길(밀기 전) 위 두 점
    q0, x0 = tr(l, 999, 0, maxf=200)
    kk = [k for k in range(12, min(len(x0), A1 + 10)) if 150 < x0[k][0] < pj[0] - 70]
    if len(kk) < 2: F(10); return None
    kt = int(r.choice(kk[:-1])); kz = [k for k in kk if kt + 6 <= k <= kt + 30]
    if not kz: F(10); return None
    ka = int(r.choice(kz))
    pt_, dt_ = perp_pt(x0, kt, side(r)*U(r, 130, 230))
    if not inside(pt_, 40) or not far(l, pt_, 150): F(11); return None
    aim = np.degrees(np.arctan2(*(x0[kt] - pt_)[::-1])); reach = float(np.hypot(*(x0[kt] - pt_))) + 110
    l['turret'] = [dict(kind='freeze', p=(round(float(pt_[0]), 1), round(float(pt_[1]), 1)), aim=round(float(aim), 1), reach=round(reach, 1),
                        period=PER, phase=round(U(r, 0, PER/60), 3))]
    l['ast'] = stream(x0, ka, r, W_, H_)
    ax, o = lattice(l, (24, 12, 8, 24, 4)); W = o['res'] == 1
    if W[:, :, 0, :, 0].any() or goodmask(o, W).sum() < 3: F(12); return None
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
            best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't147a_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
