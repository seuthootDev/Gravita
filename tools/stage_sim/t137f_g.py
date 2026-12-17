# T137f Stage 106 퍼즐 생성기(t137e_g.py 틀): 자이언트 제트 박자 출발 → 원본 펄서 + 밀리초 펄서 곁에서 밀기 하나 [L+A, L+A+N)
#  (밀기 시작 = 지나는 속도 = 켜짐 수) → 중력건이 세게 한 행성 M → 태양풍 폭풍 띠 → Goal.
#  박자 하나 240f: 제트 240 = 건 period 240 = 원본 펄서 2/2초 = 밀리초 펄서 1/1초(÷3 = 20/20f).
# python t137f_g.py <seed> <secs> → t137f_g_<seed>.json  (sim35, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, numpy as np, sim35
from scipy.ndimage import distance_transform_edt
W_, H_ = 1600, 756
PER = 240
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def per(l): return PER
def nmax(l): return int(np.ceil(l['fuel']*60*1.25)) + 2
def tr(l, L, A, N, maxf=1500, **kw):
    q = sim35.run(l, [L + A], [L + A + N], L=L, maxf=L + maxf, trace=True, **kw); return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
KEYS = (('res', np.int8, 'res'), ('used', float, 'used'), ('jet', np.int16, 'jet_f'), ('wind', np.int16, 'wind_f'), ('gun', np.int16, 'gun_f'),
        ('got', bool, 'got'), ('fr', np.int32, 'fr'))
AMAX = int(os.environ.get('AMAX', 150))
def lattice(l, st=(3, 4, 2), A=(0, AMAX), **kw):
    P = per(l); LS = np.arange(0, P, st[0]); AS = np.arange(A[0], A[1], st[1]); NS = np.arange(0, nmax(l) + 1, st[2])
    a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel(); sh = (len(LS), len(AS), len(NS))
    out = {k: np.zeros(sh, t) for k, t, _ in KEYS}
    for i, L in enumerate(LS):
        q = sim35.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + 1800, **kw)
        for k, t, s in KEYS: out[k][i] = np.asarray(q[s]).reshape(sh[1:])
    return (LS, AS, NS), out
def depth(M, st):
    if not M.any(): return 0.0
    M = np.pad(M, ((0, 0), (0, 0), (0, 1)))
    return float(distance_transform_edt(M, sampling=st).max())
def variant(l, what):
    q = copy.deepcopy(l)
    if what == 'ms_off': [p.update(item='ability_off') for p in q['pulsar'] if p.get('strong')]
    elif what == 'no_ms': q['pulsar'] = [p for p in q['pulsar'] if not p.get('strong')]
    elif what == 'no_pul': q['pulsar'] = [p for p in q['pulsar'] if p.get('strong')]
    elif what == 'jet_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'giant']
    elif what == 'gun_off': [t.update(item='ability_off') for t in q['turret']]
    elif what == 'wind_off': [w.update(item='ability_off') for w in q['wind']]
    elif what == 'no_wind': q['wind'] = []
    elif what == 'pm_down': q['planets'][1]['item'] = 'gravity_down'
    elif what == 'ms_down': [p.update(item='gravity_down') for p in q['pulsar'] if p.get('strong')]
    elif what == 'pul_down': [p.update(item='gravity_down') for p in q['pulsar'] if not p.get('strong')]
    elif what == 'jet_down': q['planets'][0]['item'] = 'gravity_down'
    elif what == 'pm_off': q['planets'][1]['item'] = 'gravity_off'
    return q
def idle_any(l, step=1):
    return any(sim35.run(l, [L], [L], L=int(L), maxf=int(L) + 1800)['res'][0] == 1 for L in range(0, per(l), step))
def goodmask(o, G): return G & (o['wind'] > 0) & (o['gun'] > 0)
def evals(l, st=None):
    st = st or tuple(int(x) for x in os.environ.get('ST', '3,4,2').split(','))
    ax, o = lattice(l, st); W = o['res'] == 1
    if W[..., 0].any() or W.sum() < 30: return None  # N = 0 칸 = 방치
    G = W & ~W[..., :1] & ~W[..., -1:]
    good = goodmask(o, G)
    s = dict(W=int(W.sum()), G=int(good.sum()))
    s['Lw'] = round(float(good.any(axis=(1, 2)).mean()), 3); s['hold'] = round(float(W[..., -1].sum()/max(W.sum(), 1)), 3)
    s['gf'] = round(float(good.sum()/W.sum()), 3); s['fuel_ok'] = round(float((good & (o['used'] <= 0.9)).sum()/max(good.sum(), 1)), 3)
    s['byp'] = round(float((W & ~good).sum()/max(W.sum(), 1)), 3)
    s['d'] = round(depth(good, st), 1)
    s['rkeep'] = 1.0; s['sav'] = 0.0; s['gkeep'] = 1.0
    if s['d'] >= float(os.environ.get('DMIN', 3)):
        q = variant(l, 'ms_off'); W2 = lattice(q, st)[1]['res'] == 1
        if not W2[..., 0].any():
            s['rkeep'] = round(float((W2 & good).sum()/max(good.sum(), 1)), 3)
            s['sav'] = round(float((W2 & ~W).sum()/max(good.sum(), 1)), 3)
        W3 = lattice(variant(l, 'gun_off'), st)[1]['res'] == 1; s['gkeep'] = round(float((W3 & good).sum()/max(good.sum(), 1)), 3)
    s['score'] = (1.1 - s['rkeep']) * (1.1 - s['gkeep']) * max(0.2, min(1.0, s['sav']/0.2)) * s['d']**3/27 * np.log1p(s['G']) \
        * max(0.05, 1 - float(os.environ.get('LWK', 5))*max(0, s['Lw'] - float(os.environ.get('LWT', 0.38)))) * min(1.0, s['Lw']/0.15) * (0.2 + s['gf']) \
        * float(np.exp(-float(os.environ.get('BYPK', 3))*s['byp'])) * s['fuel_ok'] * (1 - s['hold'])
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def objs(l):
    return [np.array(p['p']) for p in l['planets']] + [np.array(p['p']) for p in l['pulsar']] + [np.array(t['p']) for t in l['turret']] + [np.array(w['p']) for w in l['wind']]
def far(l, p, dmin): return all(np.hypot(*(p - o_)) >= dmin for o_ in objs(l))
def C(l): return dict(l, planets=[dict(p, item='ability_off') if p.get('ab') == 'giant' else p for p in l['planets']])  # 생성 중엔 제트 끔
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def gen(r):
    y0 = U(r, 200, 560); v = U(r, 230, 330); Fu = round(U(r, 0.4, 0.8), 2)
    l = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, W_, H_), fuel=Fu, margin=160.0, vmax=500.0, planets=[], pulsar=[], turret=[], wind=[])
    q, xy = tr(l, 0, 400, 0, maxf=400)
    # [1] 자이언트 제트 행성 M: 길 옆, 빔이 길을 가로지름
    k1 = int(r.integers(35, 95)); sg = 1 if r.random() < .5 else -1; pJ, d = perp_pt(xy, k1, sg*U(r, 140, 200))
    if not inside(pJ, 70): F(0); return None
    to = xy[k1] - pJ; jd = float(np.degrees(np.arctan2(to[1], to[0])) + U(r, -25, 25))
    l['planets'].append(dict(p=(float(pJ[0]), float(pJ[1])), cls=1, ab='giant', dir=round(jd, 2), phase=round(U(r, 0, 4), 2)))
    q, xy = tr(C(l), 0, 600, 0, maxf=600)
    if q['res'][0] not in (0,) and q['fr'][0] < k1 + 120: F(1); return None
    # [2] 밀리초 펄서 + 원본 펄서
    ks = [k for k in range(k1 + 45, min(len(xy) - 2, k1 + 150)) if inside(xy[k], 110) and np.hypot(*(xy[k] - pJ)) > 230]
    if not ks: F(2); return None
    k2 = ks[r.integers(len(ks))]; s2 = 1 if r.random() < .5 else -1; pM, _ = perp_pt(xy, k2, s2*U(r, 80, 160))
    k2b = min(len(xy) - 2, k2 + int(r.integers(25, 80))); pO, _ = perp_pt(xy, k2b, (s2 if r.random() < .5 else -s2)*U(r, 100, 190))
    if not (inside(pM, 60) and inside(pO, 60)) or not far(l, pM, 170) or not far(l, pO, 170) or np.hypot(*(pM - pO)) < 140: F(2); return None
    l['pulsar'] = [dict(p=(float(pM[0]), float(pM[1])), on=1.0, off=1.0, phase=round(U(r, 0, 2), 2), strong=True),
                   dict(p=(float(pO[0]), float(pO[1])), on=2.0, off=2.0, phase=round(U(r, 0, 4), 2))]
    A = max(0, k2 - int(r.integers(10, 50))); N = int(r.integers(14, 44)); l['fuel'] = round(N*U(r, 1.2, 1.6)/60, 2)
    q, xy = tr(C(l), 0, A, N, maxf=900)
    if q['res'][0] != 0 and q['fr'][0] < A + N + 90: F(3); return None
    # [3] 행성 M(건 목표) + 중력건
    ks = [k for k in range(A + N + 15, min(len(xy) - 2, A + N + 130)) if inside(xy[k], 120)]
    if not ks: F(4); return None
    k3 = ks[r.integers(len(ks))]; pP, _ = perp_pt(xy, k3, (1 if r.random() < .5 else -1)*U(r, 120, 185))
    if not inside(pP, 70) or not far(l, pP, 220): F(4); return None
    l['planets'].append(dict(p=(float(pP[0]), float(pP[1])), cls=1))
    ga = U(r, 0, 2*np.pi); rch = U(r, 110, 190); pT = pP + np.array([np.cos(ga), np.sin(ga)])*rch
    if not inside(pT, 40) or min(np.hypot(*(xy - pT).T)) < 70: F(5); return None
    aim = float(np.degrees(np.arctan2(pP[1] - pT[1], pP[0] - pT[0])))
    l['turret'] = [dict(p=(float(pT[0]), float(pT[1])), kind='gun', aim=round(aim, 2), reach=round(rch, 1), period=PER, phase=round(U(r, 0, 4), 2), target=1, up=True)]
    q, xy = tr(C(l), 0, A, N, maxf=1200)
    nP = int(np.argmin(np.hypot(*(xy - pP).T)))
    if (q['res'][0] != 0 and q['fr'][0] < nP + 60) or q['gun_f'][0] <= 0: F(6); return None
    # [4] 태양풍 폭풍 띠
    ks = [k for k in range(nP + 20, min(len(xy) - 2, nP + 110)) if inside(xy[k], 140)]
    if not ks: F(7); return None
    k4 = ks[r.integers(len(ks))]; dd = xy[k4 + 1] - xy[k4 - 1]; th = np.degrees(np.arctan2(dd[1], dd[0])) + U(r, -60, 60)
    c4 = xy[k4]
    if not far(l, c4, 170): F(7); return None
    l['wind'] = [dict(p=(float(c4[0]), float(c4[1])), size=(round(U(r, 170, 280), 1), round(U(r, 70, 110), 1)), ang=round(float(th), 2), strong=True)]
    q, xy = tr(C(l), 0, A, N, maxf=1500)
    if q['wind_f'][0] <= 0 or (q['res'][0] != 0 and q['fr'][0] < k4 + 60): F(8); return None
    ks = [g for g in range(k4 + 20, min(len(xy), k4 + 90)) if inside(xy[g], 80)]
    if not ks: F(9); return None
    G = xy[ks[r.integers(len(ks))]]
    if not far(l, G, 120): F(9); return None
    l['G'] = (float(G[0]), float(G[1]))
    return l
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, ev=0)
    while time.time() - t0 < secs:
        st['tries'] += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; s = evals(l)
        if not s: continue
        st['ev'] += 1
        if s['score'] > 0:
            print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't137f_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
