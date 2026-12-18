# T137j Stage 110 퍼즐 생성기(t137i_g 틀, sim35): 출발 → 레이저(첫 길을 비스듬히 가로지름) · 밀리초 펄서 곁 → 밀기 하나 [L+A, L+A+N)
#  → 가속 반사판 → 용암 열 가장자리 → 청색 거성 스윙바이 → 태양풍 폭풍 띠 → 웜홀 입구(퍼즐 탐색에선 임시 Goal 'G').
#  박자 PER 300 = 레이저 period = 거성 플레어 5초 = 밀리초 펄서 60f × 5. 오른쪽 피날레 거성 F는 처음부터 놓음(평소 기믹).
# python t137j_g.py <seed> <secs> → t137j_g_<seed>.json  (NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, numpy as np, sim35
from scipy.ndimage import distance_transform_edt
W_, H_ = 2160, 756
XMAX = 1250  # 퍼즐 기믹 x 상한(오른쪽은 피날레)
PER = 300
FIN_GIANT = dict(p=(1800.0, 378.0), period=5.0, on=2.0, phase=0.0, strong=True, fin=True)
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < XMAX - m + 50 and m < p[1] < H_ - m
def nmax(l): return int(np.ceil(l['fuel']*60*1.25)) + 2
def C(l): return dict(l, turret=[dict(t, item='ability_off') for t in l['turret']])
def tr(l, L, A, N, maxf=1200):
    q = sim35.run(l, [L + A], [L + A + N], L=L, maxf=L + maxf, trace=True); return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
KEYS = (('res', np.int8, 'res'), ('used', float, 'used'), ('bo', np.int16, 'bounces'), ('heat', float, 'peak_heat'), ('wind', np.int16, 'wind_f'),
        ('got', bool, 'got'), ('fr', np.int32, 'fr'))
AMAX = int(os.environ.get('AMAX', 150))
def lattice(l, st=(6, 4, 2), A=(0, AMAX), maxf=int(os.environ.get('MAXF', 1500)), **kw):
    LS = np.arange(0, PER, st[0]); AS = np.arange(A[0], A[1], st[1]); NS = np.arange(0, nmax(l) + 1, st[2])
    a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel(); sh = (len(LS), len(AS), len(NS))
    out = {k: np.zeros(sh, t) for k, t, _ in KEYS}
    for i, L in enumerate(LS):
        q = sim35.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + maxf, **kw)
        for k, t, s in KEYS: out[k][i] = np.asarray(q[s]).reshape(sh[1:])
    return (LS, AS, NS), out
def depth(M, st):
    if not M.any(): return 0.0
    M = np.pad(M, ((0, 0), (0, 0), (0, 1)))
    return float(distance_transform_edt(M, sampling=st).max())
def P(l, ab): return [p for p in l['planets'] if p.get('ab') == ab]
def variant(l, what):
    q = copy.deepcopy(l)
    if what == 'las_off': [t.update(item='ability_off') for t in q['turret']]  # 지름길 후보(스펙)
    elif what == 'ms_off': [p.update(item='ability_off') for p in q['pulsar']]  # 밀리초 → 원본 박자
    elif what == 'ref_off': [r_.update(item='ability_off') for r_ in q['refl']]  # 가속 → 원본 반사판
    elif what == 'lava_off': [p.update(item='ability_off') for p in P(q, 'fire')]  # 용암 → 화염
    elif what == 'giant_off': [s.update(item='ability_off') for s in q['sun'] if not s.get('fin')]
    elif what == 'sw_off': [w.update(item='ability_off') for w in q['wind'] if not w.get('fin')]
    elif what == 'no_ms': q['pulsar'] = []
    return q
def idle_any(l, step=1, maxf=int(os.environ.get('MAXF', 1800))):
    return any(sim35.run(l, [L], [L], L=int(L), maxf=int(L) + maxf)['res'][0] == 1 for L in range(0, PER, step))
def goodmask(o, G): return G & (o['bo'] > 0) & (o['heat'] > 0) & (o['wind'] > 0)
def evals(l, st=None):
    st = st or tuple(int(x) for x in os.environ.get('ST', '6,4,2').split(','))
    ax, o = lattice(l, st); W = o['res'] == 1
    if W[..., 0].any() or W.sum() < 30: return None
    G = W & ~W[..., :1] & ~W[..., -1:]
    good = goodmask(o, G)
    s = dict(W=int(W.sum()), G=int(good.sum()))
    s['Lw'] = round(float(good.any(axis=(1, 2)).mean()), 3); s['hold'] = round(float(W[..., -1].sum()/max(W.sum(), 1)), 3)
    s['gf'] = round(float(good.sum()/W.sum()), 3); s['fuel_ok'] = round(float((good & (o['used'] <= 0.9)).sum()/max(good.sum(), 1)), 3)
    s['byp'] = round(float((W & ~good).sum()/max(W.sum(), 1)), 3)
    s['d'] = round(depth(good, st), 1)
    s['ms'] = 1.0
    if s['d'] >= float(os.environ.get('DMIN', 3)):
        W2 = lattice(variant(l, 'ms_off'), st)[1]['res'] == 1
        s['ms'] = round(float((W2 & good).sum()/max(good.sum(), 1)), 3) if not W2[..., 0].any() else 0.9
    s['lava'] = 0.0
    if os.environ.get('LAVAK') and s['d'] >= float(os.environ.get('DMIN', 3)):
        W3 = lattice(variant(l, 'lava_off'), st)[1]['res'] == 1
        s['lava'] = round(float((W3 & ~W).sum()/max(good.sum(), 1)), 3)
    s['score'] = (0.3 + min(1.0, s['lava']/0.15) if os.environ.get('LAVAK') else 1.0) * (1.1 - s['ms']) * s['d']**3/27 * np.log1p(s['G']) \
        * max(0.05, 1 - float(os.environ.get('LWK', 5))*max(0, s['Lw'] - float(os.environ.get('LWT', 0.36)))) * min(1.0, s['Lw']/0.15) * (0.2 + s['gf']) \
        * float(np.exp(-float(os.environ.get('BYPK', 3))*s['byp'])) * s['fuel_ok'] * (1 - s['hold'])**float(os.environ.get('HOLDK', 1))
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def objs(l):
    return [np.array(p['p']) for p in l['planets']] + [np.array(s['p']) for s in l['sun']] + [np.array(t['p']) for t in l['turret']] \
        + [np.array(p['p']) for p in l['pulsar']] + [np.array(w['p']) for w in l['wind']] + [np.array(r_['p']) for r_ in l['refl']]
def far(l, p, dmin): return all(np.hypot(*(p - o_)) >= dmin for o_ in objs(l))
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def side(r): return 1 if r.random() < .5 else -1
def laser_on(l, r, xy, k):
    c = xy[k]; d = xy[k + 1] - xy[k - 1]; d = d/np.hypot(*d); th = np.radians(U(r, 15, 60))*side(r)
    u = np.array([d[0]*np.cos(th) - d[1]*np.sin(th), d[0]*np.sin(th) + d[1]*np.cos(th)])
    if r.random() < .5: u = -u
    s = U(r, 70, 170); p = c - u*s
    if not inside(p, 40) or min(np.hypot(*(xy[:k + 80] - p).T)) < 32 or not far(l, p, 60): return None
    return dict(p=(float(p[0]), float(p[1])), kind='laser', aim=round(float(np.degrees(np.arctan2(u[1], u[0]))), 2),
                reach=round(s + U(r, 60, 160), 1), period=PER, phase=round(U(r, 0, 5), 2))
def live(q, xy, k): return q['res'][0] == 0 or len(xy) > k
def gen(r):
    y0 = U(r, 100, H_ - 100); v = U(r, 140, 260); va = np.radians(U(r, -30, 30)); Fu = round(U(r, 0.4, 0.8), 2)
    l = dict(ship=(90.0, y0), v0=(round(v*np.cos(va), 2), round(v*np.sin(va), 2)), wb=(0, 0, W_, H_), fuel=Fu, margin=160.0, vmax=500.0,
             planets=[], pulsar=[], turret=[], wind=[], refl=[], sun=[dict(FIN_GIANT)])
    q, xy = tr(l, 0, 400, 0, maxf=300)
    # [1] 레이저 하나 + 밀리초 펄서
    k1 = int(r.integers(15, 55))
    if len(xy) < k1 + 90: F('short0'); return None
    t = laser_on(l, r, xy, k1)
    if t is None: F('laser'); return None
    l['turret'].append(t)
    ks = [k for k in range(k1 + 10, min(len(xy) - 2, k1 + 90)) if inside(xy[k], 90)]
    if not ks: F('ms0'); return None
    k2 = ks[r.integers(len(ks))]; pM, _ = perp_pt(xy, k2, side(r)*U(r, 70, 140))
    if not inside(pM, 60) or not far(l, pM, 110): F('ms1'); return None
    l['pulsar'] = [dict(p=(float(pM[0]), float(pM[1])), on=1.0, off=1.0, phase=round(U(r, 0, 2), 2), strong=True)]
    AS = np.clip(k2 - r.integers(-10, 50, 64), 0, None); NS = r.integers(6, max(7, int(Fu*60)), 64)
    q = sim35.run(C(l), AS, AS + NS, L=0, maxf=900, trace=True)
    X = np.array([t_[0] for t_ in q['tr']]); Y = np.array([t_[1] for t_ in q['tr']]); ok = []
    for j in range(len(AS)):
        e = int(AS[j] + NS[j]); kk = int(q['fr'][j]) if q['res'][j] else len(X)
        inn = (X[e:kk, j] > 60) & (X[e:kk, j] < XMAX) & (Y[e:kk, j] > 60) & (Y[e:kk, j] < H_ - 60)
        if len(inn) > 150 and inn[:150].all(): ok.append(j)
    if not ok: F('short1'); return None
    j = ok[r.integers(len(ok))]; A = int(AS[j]); N = int(NS[j])
    q, xy = tr(C(l), 0, A, N, maxf=900)
    TRY = int(os.environ.get('TRY', 8))
    def retry(fn):
        for _ in range(TRY):
            res_ = fn()
            if res_ is not None: return res_
        return None
    def s_ref():
        ks = [k for k in range(A + N + 10, min(len(xy) - 2, A + N + 90)) if inside(xy[k], 90)]
        if not ks: F('ref0'); return None
        k3 = ks[r.integers(len(ks))]; d = xy[k3 + 1] - xy[k3 - 1]; th = np.arctan2(d[1], d[0]) + np.radians(U(r, 25, 65))*side(r)
        c3 = xy[k3] - d/np.hypot(*d)*U(r, -10, 10)
        if not far(l, c3, 90): F('ref1'); return None
        l2 = dict(l, refl=[dict(p=(float(c3[0]), float(c3[1])), ang=round(float(th), 4), len=round(U(r, 100, 150), 1), boost=True)])
        q, x2 = tr(C(l2), 0, A, N, maxf=900)
        if q['bounces'][0] < 1 or len(x2) < k3 + 120: F('ref2'); return None
        return l2, x2, int(q['bounce_f'][0])
    o_ = retry(s_ref)
    if o_ is None: return None
    l, xy, kb = o_
    def s_lava():
        ks = [k for k in range(kb + 10, min(len(xy) - 2, kb + 70)) if inside(xy[k], 90)]
        if not ks: F('lava0'); return None
        k4 = ks[r.integers(len(ks))]; pL, _ = perp_pt(xy, k4, side(r)*U(r, 90, 140))
        if not inside(pL, 70) or not far(l, pL, 150): F('lava1'); return None
        l2 = dict(l, planets=[dict(p=(float(pL[0]), float(pL[1])), cls=1, ab='fire', strong=True)])
        q, x2 = tr(C(l2), 0, A, N, maxf=1000)
        if q['peak_heat'][0] <= 0 or (q['res'][0] != 0 and len(x2) < k4 + 120): F('lava2'); return None
        return l2, x2, k4
    o_ = retry(s_lava)
    if o_ is None: return None
    l, xy, k4 = o_
    def s_giant():
        ks = [k for k in range(k4 + 20, min(len(xy) - 2, k4 + 120)) if inside(xy[k], 60)]
        if not ks: F('g0'); return None
        k5 = ks[r.integers(len(ks))]; pG, _ = perp_pt(xy, k5, side(r)*U(r, 170, 240))
        if not (130 < pG[0] < XMAX - 60 and 130 < pG[1] < H_ - 130) or not far(l, pG, 230): F('g1'); return None
        l2 = dict(l, sun=l['sun'] + [dict(p=(float(pG[0]), float(pG[1])), period=5.0, on=2.0, phase=round(U(r, 0, 5), 2), strong=True)])
        q, x2 = tr(C(l2), 0, A, N, maxf=1200)
        if q['res'][0] in (10,) or (q['res'][0] != 0 and len(x2) < k5 + 120): F('g2'); return None
        return l2, x2, k5
    o_ = retry(s_giant)
    if o_ is None: return None
    l, xy, k5 = o_
    def s_wind():
        ks = [k for k in range(k5 + 20, min(len(xy) - 2, k5 + 120)) if inside(xy[k], 110)]
        if not ks: F('w0'); return None
        k6 = ks[r.integers(len(ks))]; dd = xy[k6 + 1] - xy[k6 - 1]; th = np.degrees(np.arctan2(dd[1], dd[0])) + U(r, 30, 100)*side(r); c6 = xy[k6]
        if not far(l, c6, 160): F('w1'); return None
        l2 = dict(l, wind=[dict(p=(float(c6[0]), float(c6[1])), size=(round(U(r, 170, 260), 1), round(U(r, 70, 100), 1)), ang=round(float(th), 2), strong=True)])
        q, x2 = tr(C(l2), 0, A, N, maxf=1300)
        if q['wind_f'][0] <= 0 or (q['res'][0] != 0 and len(x2) < k6 + 50): F('w2'); return None
        ks = [g for g in range(k6 + 15, min(len(x2), k6 + 150)) if 80 < x2[g][0] < 1300 and 80 < x2[g][1] < H_ - 80 and far(l2, x2[g], 100)]
        if not ks: F('G'); return None
        G = x2[ks[r.integers(len(ks))]]; l2['G'] = (float(G[0]), float(G[1]))
        return l2
    l = retry(s_wind)
    if l is None: return None
    ax, o = lattice(l, (25, 10, 4)); W = o['res'] == 1
    if W[..., 0].any() or goodmask(o, W).sum() < 3: F('lat'); return None
    return l

if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, ev=0)
    while time.time() - t0 < secs:
        st['tries'] += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; s = evals(l)
        if not s: print('none', flush=True); continue
        st['ev'] += 1
        if s['score'] > 0:
            print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't137j_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
