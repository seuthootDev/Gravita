# T142e Stage 115 퍼즐 생성기(t137j_g 틀, sim36): 출발(암흑 성운 속, 물리 없음) → 청색 거성 곁(플레어 박자 180f = 출발 창)
#  → 밀기 하나 [L+A, L+A+N) → 초대질량 블랙홀을 고리(180) 밖으로 멀리 지나 새총 → 가속 반사판 → TGF 곁(섬광 잠김) → 피날레 진입 원(임시 Goal 'G').
#  박자 PER 720 = 거성 180f × 4 = TGF 240f × 3 = 고리 360f × 2. 오른쪽(x > XMAX)은 피날레 자리(혜성 통로 + 초대질량 F).
# python t142e_g.py <seed> <secs> → t142e_g_<seed>.json  (NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, numpy as np, sim36
from scipy.ndimage import distance_transform_edt
W_, H_ = 1800, 756
XMAX = 1150
PER = 720
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < XMAX - m + 50 and m < p[1] < H_ - m
def nmax(l): return int(np.ceil(l['fuel']*60*1.25)) + 2
def C(l): return dict(l, sun=[dict(s, on=0.0) for s in l['sun']])  # 만들 때만 플레어 끔
def tr(l, L, A, N, maxf=1200):
    q = sim36.run(l, [L + A], [L + A + N], L=L, maxf=L + maxf, trace=True); return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
KEYS = (('res', np.int8, 'res'), ('used', float, 'used'), ('bo', np.int16, 'bounces'), ('lock', np.int16, 'lock_f'), ('fr', np.int32, 'fr'), ('ff', np.int32, 'fin_f'))
AMAX = int(os.environ.get('AMAX', 150))
def lattice(l, st=(8, 4, 2), A=(0, AMAX), maxf=int(os.environ.get('MAXF', 1500)), **kw):
    LS = np.arange(0, PER, st[0]); AS = np.arange(A[0], A[1], st[1]); NS = np.arange(0, nmax(l) + 1, st[2])
    a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel(); sh = (len(LS), len(AS), len(NS))
    out = {k: np.zeros(sh, t) for k, t, _ in KEYS}
    for i, L in enumerate(LS):
        q = sim36.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + maxf, **kw)
        for k, t, s in KEYS: out[k][i] = np.asarray(q[s]).reshape(sh[1:])
    out['fr'] = out['fr'] + 0  # 절대 frame(L 포함)
    return (LS, AS, NS), out
def depth(M, st):
    if not M.any(): return 0.0
    M = np.pad(M, ((0, 0), (0, 0), (0, 1)))
    return float(distance_transform_edt(M, sampling=st).max())
def variant(l, what):
    q = copy.deepcopy(l)
    if what == 'giant_off': [s.update(item='ability_off') for s in q['sun']]
    elif what == 'sm_plain': [h.update(item='ability_off') for h in q['smbh'] if not h.get('fin')]
    elif what == 'ref_off': [r_.update(item='ability_off') for r_ in q['refl']]
    elif what == 'tgf_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'tgf']
    elif what == 'no_sm': q['smbh'] = [h for h in q['smbh'] if h.get('fin')]
    return q
def idle_any(l, step=1, maxf=int(os.environ.get('MAXF', 1800))):
    LS = np.arange(0, PER, step)
    return any(sim36.run(l, [L], [L], L=int(L), maxf=int(L) + maxf)['res'][0] == 1 for L in LS)
def clu(fr, w=50, per=180):
    """이긴 칸 도착 frame(mod per) 중 가장 많이 든 w 창의 비율(피날레 고리 틈 박자 맞춤용)."""
    if len(fr) == 0: return 0.0
    m = np.asarray(fr) % per; h = np.bincount(m, minlength=per); hh = np.concatenate([h, h[:w]]); c = np.convolve(hh, np.ones(w, int), 'valid')[:per]
    return float(c.max()/len(fr))
def evals(l, st=None):
    st = st or tuple(int(x) for x in os.environ.get('ST', '8,4,2').split(','))
    ax, o = lattice(l, st); W = o['res'] == 1
    if W[..., 0].any() or W.sum() < 30: return None
    good = W & ~W[..., :1] & ~W[..., -1:] & (o['bo'] > 0)
    s = dict(W=int(W.sum()), G=int(good.sum()))
    s['Lw'] = round(float(good.any(axis=(1, 2)).mean()), 3); s['hold'] = round(float(W[..., -1].sum()/max(W.sum(), 1)), 3)
    s['gf'] = round(float(good.sum()/W.sum()), 3); s['fuel_ok'] = round(float((good & (o['used'] <= 0.9)).sum()/max(good.sum(), 1)), 3)
    s['d'] = round(depth(good, st), 1); s['clu'] = round(clu(o['fr'][good]), 3)
    s['sm'] = 1.0
    if s['d'] >= float(os.environ.get('DMIN', 3)):
        W2 = lattice(variant(l, 'sm_plain'), st)[1]['res'] == 1
        s['sm'] = round(float((W2 & good).sum()/max(good.sum(), 1)), 3)
    s['score'] = (1.1 - s['sm']) * s['d']**3/27 * np.log1p(s['G']) * s['clu']**2 \
        * max(0.05, 1 - 5*max(0, s['Lw'] - 0.36)) * min(1.0, s['Lw']/0.12) * (0.2 + s['gf']) * s['fuel_ok'] * (1 - s['hold'])
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def objs(l):
    return [np.array(p['p']) for p in l['planets']] + [np.array(s['p']) for s in l['sun']] + [np.array(r_['p']) for r_ in l['refl']]
def far(l, p, dmin):
    return all(np.hypot(*(p - o_)) >= dmin for o_ in objs(l)) and all(np.hypot(*(p - np.array(h['p']))) >= 200 + dmin*0.5 for h in l['smbh'])
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def side(r): return 1 if r.random() < .5 else -1
def gen(r):
    y0 = U(r, 150, H_ - 150); v = U(r, 140, 240); va = np.radians(U(r, -25, 25)); Fu = round(U(r, 0.45, 0.85), 2)
    l = dict(ship=(90.0, y0), v0=(round(v*np.cos(va), 2), round(v*np.sin(va), 2)), wb=(0, 0, W_, H_), fuel=Fu, margin=160.0, vmax=500.0,
             planets=[], sun=[], smbh=[], refl=[], clouds=[], comet=[])
    TRY = int(os.environ.get('TRY', 8))
    def retry(fn):
        for _ in range(TRY):
            res_ = fn()
            if res_ is not None: return res_
        return None
    q, xy = tr(l, 0, 400, 0, maxf=300)
    def s_giant():
        ks = [k for k in range(15, min(len(xy) - 2, 70)) if inside(xy[k], 60)]
        if not ks: F('g0'); return None
        k1 = ks[r.integers(len(ks))]; pG, _ = perp_pt(xy, k1, side(r)*U(r, 190, 260))
        if not (150 < pG[0] < XMAX - 100 and 150 < pG[1] < H_ - 150): F('g1'); return None
        l2 = dict(l, sun=[dict(p=(float(pG[0]), float(pG[1])), period=3.0, on=round(U(r, 0.8, 1.4), 2), phase=round(U(r, 0, 3), 2), strong=True)])
        q, x2 = tr(C(l2), 0, 400, 0, maxf=300)
        if q['res'][0] != 0 and len(x2) < k1 + 40: F('g2'); return None
        return l2, k1
    o_ = retry(s_giant)
    if o_ is None: return None
    l, k1 = o_
    AS = np.clip(k1 + r.integers(-15, 60, 64), 0, None); NS = r.integers(6, max(7, int(l['fuel']*60)), 64)
    q = sim36.run(C(l), AS, AS + NS, L=0, maxf=900, trace=True)
    X = np.array([t_[0] for t_ in q['tr']]); Y = np.array([t_[1] for t_ in q['tr']]); ok = []
    for j in range(len(AS)):
        e = int(AS[j] + NS[j]); kk = int(q['fr'][j]) if q['res'][j] else len(X)
        inn = (X[e:kk, j] > 60) & (X[e:kk, j] < XMAX) & (Y[e:kk, j] > 60) & (Y[e:kk, j] < H_ - 60)
        if len(inn) > 120 and inn[:120].all(): ok.append(j)
    if not ok: F('short1'); return None
    j = ok[r.integers(len(ok))]; A = int(AS[j]); N = int(NS[j])
    q, xy = tr(C(l), 0, A, N, maxf=900)
    def s_sm():
        ks = [k for k in range(A + N + 5, min(len(xy) - 2, A + N + 80)) if inside(xy[k], 100)]
        if not ks: F('sm0'); return None
        k2 = ks[r.integers(len(ks))]; pS, _ = perp_pt(xy, k2, side(r)*U(r, 215, 320))
        if not (120 < pS[0] < XMAX - 60 and 120 < pS[1] < H_ - 120) or not far(l, pS, 200): F('sm1'); return None
        l2 = dict(l, smbh=[dict(p=(float(pS[0]), float(pS[1])), phase=round(U(r, 0, 360), 1))])
        q, x2 = tr(C(l2), 0, A, N, maxf=900)
        if q['res'][0] != 0 and len(x2) < k2 + 100: F('sm2'); return None
        d0 = xy[min(len(xy) - 1, k2 + 60)] - xy[k2]; d1 = x2[min(len(x2) - 1, k2 + 60)] - x2[k2]
        tur = abs(np.degrees(np.arctan2(d0[0]*d1[1] - d0[1]*d1[0], d0 @ d1)))
        if tur < 20: F('sm3'); return None
        return l2, x2, k2
    o_ = retry(s_sm)
    if o_ is None: return None
    l, xy, k2 = o_
    def s_ref():
        ks = [k for k in range(k2 + 20, min(len(xy) - 2, k2 + 110)) if inside(xy[k], 90)]
        if not ks: F('ref0'); return None
        k3 = ks[r.integers(len(ks))]; d = xy[k3 + 1] - xy[k3 - 1]; th = np.arctan2(d[1], d[0]) + np.radians(U(r, 25, 65))*side(r)
        c3 = xy[k3] - d/np.hypot(*d)*U(r, -10, 10)
        if not far(l, c3, 90): F('ref1'); return None
        l2 = dict(l, refl=[dict(p=(float(c3[0]), float(c3[1])), ang=round(float(th), 4), len=round(U(r, 100, 150), 1), boost=True)])
        q, x2 = tr(C(l2), 0, A, N, maxf=900)
        if q['bounces'][0] < 1 or len(x2) < k3 + 80: F('ref2'); return None
        return l2, x2, int(q['bounce_f'][0])
    o_ = retry(s_ref)
    if o_ is None: return None
    l, xy, kb = o_
    def s_tgf():
        ks = [k for k in range(kb + 8, min(len(xy) - 2, kb + 60)) if inside(xy[k], 80)]
        if not ks: F('t0'); return None
        k4 = ks[r.integers(len(ks))]; pT, _ = perp_pt(xy, k4, side(r)*U(r, 45, 85))
        if not inside(pT, 60) or not far(l, pT, 110): F('t1'); return None
        l2 = dict(l, planets=[dict(p=(float(pT[0]), float(pT[1])), cls=0, ab='tgf', phase=round(U(r, 0, 4), 2))])
        q, x2 = tr(C(l2), 0, A, N, maxf=1000)
        if q['res'][0] != 0 and len(x2) < k4 + 60: F('t2'); return None
        ks = [g for g in range(k4 + 15, min(len(x2), k4 + 150)) if 850 < x2[g][0] < XMAX + 30 and 90 < x2[g][1] < H_ - 90 and far(l2, x2[g], 90)]
        if not ks: F('G'); return None
        G = x2[ks[r.integers(len(ks))]]; l2['G'] = (float(G[0]), float(G[1]))
        return l2
    l = retry(s_tgf)
    if l is None: return None
    ax, o = lattice(l, (24, 10, 4)); W = o['res'] == 1
    if W[..., 0].any() or (W & (o['bo'] > 0)).sum() < 3: F('lat'); return None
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
            print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't142e_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
