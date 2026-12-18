# T142a Stage 111 퍼즐 생성기(t137i_g 틀 + 밀기 둘): 혜성(꼬리)·소행성이 출발 길을 가로지름(period 300f) → 블루 제트 빔 →
#  용암(강화) 곁 → 충전 정거장 급유 → 밀기 2 → 행성 M 곁 → Goal.
#  밀기 1 [L+A1, L+A1+N1), 밀기 2 [L+A1+N1+G, +N2) (G = 두 밀기 사이 틈, 겹침 없음).
# python t142a_g.py <seed> <secs> → t142a_g_<seed>.json  (sim36, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, numpy as np, sim36
from scipy.ndimage import distance_transform_edt
W_, H_ = 1440, 756
PER = int(os.environ.get("PER", 300))
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def nmax(l): return int(np.ceil(l['fuel']*60)) + 2
KEYS = (('res', np.int8, 'res'), ('used', np.float32, 'used'), ('jet', np.int16, 'jet_f'), ('ch', np.int16, 'charge_f'),
        ('heat', np.float32, 'peak_heat'), ('got', bool, 'got'), ('fr', np.int16, 'fr'))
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
        q = sim36.run(l, A, B, A2=A2, B2=B2, L=int(L), maxf=int(L) + 1300, **kw)
        for k, t, s in KEYS: out[k][i] = np.asarray(q[s]).reshape(sh[1:])
    return ax, out
def depth(M, st):
    if not M.any(): return 0.0
    M = np.pad(M, ((0, 0),)*4 + ((0, 1),))
    return float(distance_transform_edt(M, sampling=st).max())
def goodmask(o, W):  # 좋은 승리: 제트 빔 · 급유 · 용암 열 거침 · 밀기 1·2 모두 씀
    return W & (o['jet'] > 0) & (o['ch'] >= 0) & (o['heat'] > 0.05)
def variant(l, what):
    q = copy.deepcopy(l)
    if what == 'comet_off': [c.update(item='ability_off') for c in q['comet']]  # 지름길 후보: 꼬리 없음 = 소행성
    elif what == 'lava_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'fire']  # 원본 화염
    elif what == 'jet_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'blue']
    elif what == 'pl_down': [p.update(item='gravity_down') for p in q['planets'] if not p.get('ab')]
    elif what == 'no_ch': q['charger'] = []
    return q
def idle_any(l, step=1):
    return any(sim36.run(l, [L], [L], L=int(L), maxf=int(L) + 1300)['res'][0] == 1 for L in range(0, PER, step))
def evals(l, st=None):
    st = st or tuple(int(x) for x in os.environ.get('ST', '10,6,4,12,3').split(','))
    ax, o = lattice(l, st); W = o['res'] == 1
    if W[:, :, 0, :, 0].any() or W.sum() < 30: return None  # 밀기 없음 = 방치
    W2 = lattice(variant(l, 'no_ch'), st)[1]['res'] == 1  # 정거장 없이도 이기는 입력 = 연료 판단 아님
    good = goodmask(o, W) & ~W[:, :, :, :, :1] & ~W[:, :, :1] & ~W2  # 밀기 2 없이도 이기면 밀기 2 판단 아님 · 밀기 1 없이 이기면 아님
    s = dict(W=int(W.sum()), G=int(good.sum()), chbyp=round(float((W & W2).sum()/W.sum()), 3))
    if s['G'] == 0: return None
    s['Lw'] = round(float(good.any(axis=(1, 2, 3, 4)).mean()), 3)
    s['gf'] = round(float(good.sum()/W.sum()), 3)
    s['fuel60'] = round(float((good & (o['used'] >= 0.6)).sum()/max(good.sum(), 1)), 3)
    s['d'] = round(depth(good, st), 1)
    s['noch'] = s['comet'] = s['lava'] = -1.0
    if s['d'] >= float(os.environ.get('DMIN', 6)):
        s['noch'] = s['chbyp']
        o3 = lattice(variant(l, 'comet_off'), st)[1]; W3 = o3['res'] == 1
        s['idle_c'] = bool(W3[:, :, 0, :, 0].any())
        s['comet'] = round(float(goodmask(o3, W3).any(axis=(1, 2, 3, 4)).mean()), 3)  # 무효 때 창
        W4 = lattice(variant(l, 'lava_off'), st)[1]['res'] == 1; s['lava'] = round(float((W4 & good).sum()/good.sum()), 3)
        s['lava_new'] = round(float((W4 & ~W).sum()/good.sum()), 3)
    s['score'] = 0.0
    if s['noch'] >= 0:
        s['score'] = s['d']**2/36 * np.log1p(s['G']) * (1.1 - s['noch']) * min(1.0, s['Lw']/0.15) \
            * max(0.05, 1 - 5*max(0, s['Lw'] - 0.38)) * max(0.1, min(1.0, (s['comet'] - s['Lw'])/0.1)) \
            * (0.3 + min(abs(1 - s['lava']) + s['lava_new'], 0.7)) * (0.2 + s['fuel60']) * (0.0 if s.get('idle_c') else 1.0)
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def objs(l): return [np.array(p['p']) for p in l['planets']] + [np.array(c) for c in l['charger']]
def far(l, p, dmin): return all(np.hypot(*(p - o_)) >= dmin for o_ in objs(l))
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def side(r): return 1 if r.random() < .5 else -1
def tr(l, A, N, A2=0, N2=0, maxf=1300):
    q = sim36.run(l, [A], [A + N], A2=[A2], B2=[A2 + N2], L=0, maxf=maxf, trace=True)
    return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
def gen(r):
    v = U(r, 120, 190); y0 = U(r, 160, H_ - 160); va = np.radians(U(r, -20, 20))
    l = dict(ship=(90.0, round(y0, 1)), v0=(round(v*np.cos(va), 2), round(v*np.sin(va), 2)), wb=(0, 0, W_, H_), fuel=round(U(r, 0.45, 0.75), 2),
             margin=160.0, vmax=500.0, planets=[], charger=[], comet=[], ast=[])
    q, xy = tr(l, 0, 0, maxf=400)
    # [2] 블루 제트(S): 직선 길 x 380~620 옆 60~110, 빔이 길을 비스듬히 가로지름
    ks = [k for k in range(len(xy)) if 380 < xy[k][0] < 620 and inside(xy[k], 90)]
    if not ks: F(0); return None
    k = ks[r.integers(len(ks))]; pj, d = perp_pt(xy, k, side(r)*U(r, 60, 110))
    to = xy[k] - pj; ang = np.degrees(np.arctan2(to[1], to[0])); fw = np.degrees(np.arctan2(d[1], d[0]))
    dd = ((fw - ang + 180) % 360) - 180; jd = ang + np.sign(dd)*U(r, 10, 50)
    l['planets'].append(dict(p=(round(float(pj[0]), 1), round(float(pj[1]), 1)), cls=0, ab='blue', dir=round(float(jd), 1)))
    # 밀기 1 표본: 빔을 지나고 오래 사는 것
    tk = int(l['fuel']*60); A = r.integers(0, 110, 60); N = r.integers(int(tk*0.85), tk + 1, 60)
    q = sim36.run(l, A, A + N, L=0, maxf=700)
    ok = [j for j in range(60) if q['jet_f'][j] >= 3 and q['res'][j] in (0, 4) and q['fr'][j] >= 300]
    if not ok: F(1); return None
    j = ok[r.integers(len(ok))]; A1, N1 = int(A[j]), int(N[j])
    q, xy = tr(l, A1, N1, maxf=900); n = len(xy) - 2
    kj = int(np.argmin(np.hypot(*(xy - pj).T)))
    def put(k0, k1, o0, o1, dmin, m=60):
        ks = [k for k in range(k0, min(n, k1)) if inside(xy[k], 70)]
        if not ks: return None, None
        for _ in range(15):
            k = ks[r.integers(len(ks))]; p, _d = perp_pt(xy, k, side(r)*U(r, o0, o1))
            if inside(p, m) and far(l, p, dmin): return k, p
        return None, None
    # [2] 용암(M, 강화): 제트 뒤 길 옆 110~160 → 열이 오르되 실패 아님
    for _ in range(6):
        kl, pl = put(kj + 20, kj + 120, float(os.environ.get('LO0', 110)), float(os.environ.get('LO1', 170)), 170)
        if pl is None: continue
        l2 = copy.deepcopy(l); l2['planets'].append(dict(p=(round(float(pl[0]), 1), round(float(pl[1]), 1)), cls=1, ab='fire', strong=True))
        q2, xy2 = tr(l2, A1, N1, maxf=900)
        if q2['res'][0] in (0, 1, 4) and 0.5 < q2['peak_heat'][0] < 0.95 and len(xy2) > kl + 150: l = l2; xy = xy2; n = len(xy) - 2; break
    else: F(2); return None
    # [3] 정거장: 용암 뒤 길 위
    kc_ = [k for k in range(kl + 30, min(n, kl + 140)) if inside(xy[k], 80) and far(l, xy[k], 120)]
    if not kc_: F(3); return None
    kc = kc_[r.integers(len(kc_))]; l['charger'] = [(round(float(xy[kc][0]), 1), round(float(xy[kc][1]), 1))]
    # 밀기 2 표본 → 그 길 옆 행성 M, 길 위 Goal
    tk = int(l['fuel']*60); N2 = max(4, (tk - N1) + int(U(r, 0.6, 1.0)*tk*0.3))
    A2 = kc + int(U(r, 3, 60))
    q, xy = tr(l, A1, N1, A2, N2, maxf=1300); n = len(xy) - 2
    if q['charge_f'][0] < 0 or q['res'][0] not in (0, 1, 4) or n < A2 + 80: F(4); return None
    km, pm = put(A2 + 10, A2 + 120, float(os.environ.get('MO0', 75)), float(os.environ.get('MO1', 120)), 170)
    if pm is None: F(5); return None
    l['planets'].append(dict(p=(round(float(pm[0]), 1), round(float(pm[1]), 1)), cls=1))
    q, xy = tr(l, A1, N1, A2, N2, maxf=1300); n = len(xy) - 2
    if q['res'][0] not in (0, 1, 4): F(6); return None
    qb, xb = tr(l, A1, N1, A2, max(0, tk - N1), maxf=1300)  # 정거장 없이 낼 수 있는 밀기 2 → 그 길에서 먼 Goal만
    def dB(p): return float(np.hypot(*(xb - p).T).min())
    kg_ = [g for g in range(km + 25, min(n, km + 320)) if inside(xy[g], 70) and far(l, xy[g], 110) and dB(xy[g]) > float(os.environ.get('GB', 100))]
    if not kg_: F(7); return None
    G = xy[kg_[r.integers(len(kg_))]]; l['G'] = (round(float(G[0]), 1), round(float(G[1]), 1))
    # [1] 혜성·소행성: 출발 직선 길(밀기 전) 위 두 점을 세로로 가로지름, period 5초
    q0, x0 = tr(l, 999, 0, maxf=200)
    kk = [k for k in range(15, min(len(x0), A1 + 10)) if 140 < x0[k][0] < pj[0] - 60]
    if len(kk) < 2: F(8); return None
    kc1, ka1 = sorted(r.choice(kk, 2, replace=False))
    for key, k_, sp in (('comet', kc1, U(r, 50, 90)), ('ast', ka1, U(r, 40, 80))):
        p_, d_ = perp_pt(x0, int(k_), 0.0); nv = np.array([-d_[1], d_[0]])*side(r)*sp
        p0 = p_ - nv*2.5
        l[key].append(dict(p=(round(float(p0[0]), 1), round(float(p0[1]), 1)), v=(round(float(nv[0]), 1), round(float(nv[1]), 1)),
                           phase=round(U(r, 0, 5), 2), period=5.0))
    ax, o = lattice(l, (25, 12, 8, 24, 4)); W = o['res'] == 1
    if W[:, :, 0, :, 0].any() or goodmask(o, W).sum() < 3: F(9); return None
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
            best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't142a_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
