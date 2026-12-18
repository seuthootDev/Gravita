# T137i Stage 109 퍼즐 생성기(t137g_g.py 틀): 청색 거성(플레어 박자 300f, 켜짐 2초 × 1.5) 곁을 크게 돌며 밀기 하나 [L+A, L+A+N)
#  → 붉은 요정 부채꼴(급유 + 열) → 액체질소 서리(감속) → 행성 L → 마그네타 SGR 링 사이 → Goal. 박자 PER 300 = 플레어 = SGR.
# python t137i_g.py <seed> <secs> → t137i_g_<seed>.json  (sim35, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, numpy as np, sim35
from scipy.ndimage import distance_transform_edt
W_, H_ = 1600, 756
PER = 300
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def nmax(l): return int(np.ceil(l['fuel']*60*1.25)) + 2
def tr(l, L, A, N, maxf=1500, **kw):
    q = sim35.run(l, [L + A], [L + A + N], L=L, maxf=L + maxf, trace=True, **kw); return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
KEYS = (('res', np.int8, 'res'), ('used', float, 'used'), ('spr', np.int16, 'sprite_f'), ('frost', np.int16, 'frost_f'), ('mgr', np.int16, 'mgr_f'),
        ('heat', float, 'peak_heat'), ('got', bool, 'got'), ('fr', np.int32, 'fr'))
AMAX = int(os.environ.get('AMAX', 150))
def lattice(l, st=(6, 4, 2), A=(0, AMAX), **kw):
    LS = np.arange(0, PER, st[0]); AS = np.arange(A[0], A[1], st[1]); NS = np.arange(0, nmax(l) + 1, st[2])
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
def P(l, ab): return [p for p in l['planets'] if p.get('ab') == ab]
def variant(l, what):
    q = copy.deepcopy(l)
    if what == 'giant_off': [s.update(item='ability_off') for s in q['sun']]  # 청색 거성 → 태양 수치(지름길 후보)
    elif what == 'giant_down': [s.update(item='gravity_down') for s in q['sun']]
    elif what == 'ln2_off': [p.update(item='ability_off') for p in P(q, 'ice')]  # 액체질소 → 원본 서리
    elif what == 'spr_off': [p.update(item='ability_off') for p in P(q, 'sprite')]
    elif what == 'mgr_off': [p.update(item='ability_off') for p in P(q, 'magnetar')]
    elif what == 'pl_down': [p.update(item='gravity_down') for p in P(q, None)]
    return q
def idle_any(l, step=1):
    return any(sim35.run(l, [L], [L], L=int(L), maxf=int(L) + 1800)['res'][0] == 1 for L in range(0, PER, step))
def goodmask(o, G): return G & (o['spr'] > 0) & (o['frost'] > 0) & ((o['mgr'] > 0) | (os.environ.get('NOMGR') == '1'))
def evals(l, st=None):
    st = st or tuple(int(x) for x in os.environ.get('ST', '6,4,2').split(','))
    ax, o = lattice(l, st); W = o['res'] == 1
    if W[..., 0].any() or W.sum() < 30: return None  # N = 0 칸 = 방치
    G = W & ~W[..., :1] & ~W[..., -1:]
    good = goodmask(o, G)
    s = dict(W=int(W.sum()), G=int(good.sum()))
    s['Lw'] = round(float(good.any(axis=(1, 2)).mean()), 3); s['hold'] = round(float(W[..., -1].sum()/max(W.sum(), 1)), 3)
    s['gf'] = round(float(good.sum()/W.sum()), 3); s['fuel_ok'] = round(float((good & (o['used'] <= 0.9)).sum()/max(good.sum(), 1)), 3)
    s['byp'] = round(float((W & ~good).sum()/max(W.sum(), 1)), 3)
    s['d'] = round(depth(good, st), 1)
    s['rkeep'] = 1.0; s['sav'] = 0.0
    if s['d'] >= float(os.environ.get('DMIN', 3)):
        W2 = lattice(variant(l, 'giant_off'), st)[1]['res'] == 1
        if not W2[..., 0].any():
            s['rkeep'] = round(float((W2 & good).sum()/max(good.sum(), 1)), 3); s['sav'] = round(float((W2 & ~W).sum()/max(good.sum(), 1)), 3)
        else: s['rkeep'] = 0.9; s['sav'] = -1
    s['score'] = (1.1 - s['rkeep']) * max(0.2, min(1.0, max(s['sav'], 0)/0.2)) * s['d']**3/27 * np.log1p(s['G']) \
        * max(0.05, 1 - float(os.environ.get('LWK', 5))*max(0, s['Lw'] - float(os.environ.get('LWT', 0.38)))) * min(1.0, s['Lw']/0.15) * (0.2 + s['gf']) \
        * float(np.exp(-float(os.environ.get('BYPK', 3))*s['byp'])) * s['fuel_ok'] * (1 - s['hold'])**float(os.environ.get('HOLDK', 1))
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def objs(l): return [np.array(p['p']) for p in l['planets']] + [np.array(s['p']) for s in l['sun']]
def far(l, p, dmin): return all(np.hypot(*(p - o_)) >= dmin for o_ in objs(l))
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def side(r): return 1 if r.random() < .5 else -1
def gen(r):
    v = U(r, 160, 320); gx = U(r, 330, 600); gy = U(r, 180, H_ - 180); y0 = U(r, 80, H_ - 80)
    if abs(y0 - gy) < 200: F(0); return None
    va = np.radians(U(r, -35, 35)); l = dict(ship=(90.0, y0), v0=(round(v*np.cos(va), 2), round(v*np.sin(va), 2)), wb=(0, 0, W_, H_), fuel=0.6, margin=160.0, vmax=500.0, planets=[], sun=[])
    # [1] 청색 거성: (L, A, N) 작은 묶음 중 거성을 150~240에서 스치고 맵 안에 오래 남는 것 하나
    gp = np.array([gx, gy]); l['sun'] = [dict(p=(gx, gy), period=5.0, on=2.0, phase=round(U(r, 0, 5), 2), strong=True)]
    l['fuel'] = round(U(r, 0.35, 0.6), 2)
    LS = np.repeat(np.arange(0, 300, 25), 8); AS = r.integers(0, 120, len(LS)); NS = r.integers(10, int(l['fuel']*60), len(LS))
    q = sim35.run(l, LS + AS, LS + AS + NS, L=0, maxf=1000, trace=True)
    X = np.array([t[0] for t in q['tr']]); Y = np.array([t[1] for t in q['tr']]); ok = []
    for j in range(len(LS)):
        k = int(q['fr'][j]); live = k - LS[j]
        if q['res'][j] in (10, 2, 5) or live < int(os.environ.get("LIVE", 250)): continue
        d = np.hypot(X[LS[j]:k, j] - gx, Y[LS[j]:k, j] - gy)
        if 150 < d.min() < 240 and len(d) - int(np.argmin(d)) >= int(os.environ.get('AFTER', 200)): ok.append(j)
    if not ok: F(1); return None
    j = ok[r.integers(len(ok))]; LL = 0; A = int(LS[j] + AS[j]); N = int(NS[j])
    q, xy = tr(l, LL, A, N, maxf=1000); gx, gy = gp
    # [2~5] 거성만의 길(xy) 위에 한 번에 놓음: 요정 → 액체질소 → 마그네타 → Goal, 행성 L은 길 옆 아무 데. 그 뒤 거친 격자로 좋은 승리 있나 봄.
    nG = int(np.argmin(np.hypot(*(xy - gp).T))); n = len(xy) - 2
    def put(k0, k1, o0, o1, dmin, m=60):
        ks = [k for k in range(k0, min(n, k1)) if inside(xy[k], 70)]
        if not ks: return None, None
        for _ in range(15):
            k = ks[r.integers(len(ks))]; p, _d = perp_pt(xy, k, side(r)*U(r, o0, o1))
            if inside(p, m) and far(l, p, dmin): return k, p
        return None, None
    cls = int(r.integers(0, 2)); k2, pS = put(nG + 15, nG + 90, 85, 170 if cls else 140, 190)
    if pS is None: F(2); return None
    fan = float(np.degrees(np.arctan2(*(xy[k2] - pS)[::-1])))
    l['planets'].append(dict(p=(float(pS[0]), float(pS[1])), cls=cls, ab='sprite', fan=round(fan, 1)))
    k3, pI = put(k2 + 18, k2 + 80, 75, 125, 160)
    if pI is None: F(4); return None
    l['planets'].append(dict(p=(float(pI[0]), float(pI[1])), cls=0, ab='ice', strong=True))
    k5, pM = put(k3 + 18, k3 + 90, 60, 95, 160)
    if pM is None: F(8); return None
    ks = [g for g in range(k5 + 8, min(n, k5 + 60)) if inside(xy[g], 70) and far(l, xy[g], 110)]
    if not ks: F(9); return None
    G = xy[ks[r.integers(len(ks))]]; l['G'] = (float(G[0]), float(G[1]))
    k4, pL = put(nG, k5, 160, 250, 210, 75)
    if pL is None or np.hypot(*(pL - G)) < 140: F(6); return None
    l['planets'].append(dict(p=(float(pL[0]), float(pL[1])), cls=2))
    l['planets'].append(dict(p=(float(pM[0]), float(pM[1])), cls=0, ab='magnetar', spin=side(r), phase=round(U(r, 0, 5), 2)))
    ax, o = lattice(l, (25, 10, 4)); W = o['res'] == 1
    if W[..., 0].any() or goodmask(o, W).sum() < 3: F(7); return None
    return l

if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, ev=0)
    while time.time() - t0 < secs:
        st['tries'] += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; s = evals(l)
        if not s: print('none', flush=True); continue
        st['ev'] += 1
        if s['score'] <= 0: print('zero', s, flush=True)
        if s['score'] > 0:
            print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't137i_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
