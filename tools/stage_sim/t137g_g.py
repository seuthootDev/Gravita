# T137g Stage 107 퍼즐 생성기(t137f_g.py 틀): 설치탄이 놓는 일반 바람 띠(박자 480f, 켜짐 240f) 곁 출발 →
#  TGF 행성 곁에서 밀기 하나 [L+A, L+A+N)(섬광 때 영역 안이면 잠김 = 밀기 잘림) → 태양풍 폭풍 띠(×2, 안에선 손 뗌 — 밀면 맵 밖)
#  → 가스 구름 속 블랙홀 스침 → 용암 행성 곁 → Goal.  박자 PER 720 = 설치 720(켜짐 240 = 33%) = TGF 240 × 3.
# python t137g_g.py <seed> <secs> → t137g_g_<seed>.json  (sim35, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, numpy as np, sim35
from scipy.ndimage import distance_transform_edt
W_, H_ = 1600, 756
PER = 720
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def nmax(l): return int(np.ceil(l['fuel']*60*1.25)) + 2
def tr(l, L, A, N, maxf=1500, **kw):
    q = sim35.run(l, [L + A], [L + A + N], L=L, maxf=L + maxf, trace=True, **kw); return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
KEYS = (('res', np.int8, 'res'), ('used', float, 'used'), ('wind', np.int16, 'wind_f'), ('cloud', np.int16, 'cloud_f'), ('lock', np.int16, 'lock_f'),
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
def variant(l, what):
    q = copy.deepcopy(l)
    if what == 'sw_off': [w.update(item='ability_off') for w in q['wind'] if w.get('strong')]  # 태양풍 → 원본 120
    elif what == 'no_sw': q['wind'] = [w for w in q['wind'] if not w.get('strong')]
    elif what == 'dep_off': [t.update(item='ability_off') for t in q['turret'] if t['kind'] == 'deploy']
    elif what == 'tgf_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'tgf']
    elif what == 'lava_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'fire']
    elif what == 'bh_down': q['bh_item'] = ['gravity_down']
    elif what == 'bh_off': q['bh_item'] = ['gravity_off']
    elif what == 'no_cloud': q['clouds'] = []
    elif what == 'tgf_down': [p.update(item='gravity_down') for p in q['planets'] if p.get('ab') == 'tgf']
    elif what == 'lava_down': [p.update(item='gravity_down') for p in q['planets'] if p.get('ab') == 'fire']
    return q
def idle_any(l, step=1):
    return any(sim35.run(l, [L], [L], L=int(L), maxf=int(L) + 1800)['res'][0] == 1 for L in range(0, PER, step))
def goodmask(o, G): return G & (o['wind'] > 0) & (o['cloud'] > 0)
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
    s['rkeep'] = 1.0; s['sav'] = 0.0; s['tnew'] = 0.0
    if s['d'] >= float(os.environ.get('DMIN', 3)):
        W2 = lattice(variant(l, 'sw_off'), st)[1]['res'] == 1; s['rkeep'] = round(float((W2 & good).sum()/max(good.sum(), 1)), 3)
        q = variant(l, 'bh_down'); W3 = lattice(q, st)[1]['res'] == 1
        if not W3[..., 0].any(): s['sav'] = round(float((W3 & ~W).sum()/max(good.sum(), 1)), 3)
        W4 = lattice(variant(l, 'tgf_off'), st)[1]['res'] == 1; s['tnew'] = round(float((W4 & ~W).sum()/max(good.sum(), 1)), 3)
    s['score'] = (1.1 - s['rkeep']) * (0.3 + min(1.0, s['tnew']/0.15)) * max(0.2, min(1.0, s['sav']/0.2)) * s['d']**3/27 * np.log1p(s['G']) \
        * max(0.05, 1 - float(os.environ.get('LWK', 5))*max(0, s['Lw'] - float(os.environ.get('LWT', 0.38)))) * min(1.0, s['Lw']/0.15) * (0.2 + s['gf']) \
        * float(np.exp(-float(os.environ.get('BYPK', 3))*s['byp'])) * s['fuel_ok'] * (1 - s['hold'])
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def objs(l):
    return [np.array(p['p']) for p in l['planets']] + [np.array(t['p']) for t in l['turret']] + [np.array(w['p']) for w in l['wind']] + [np.array(b) for b in l['bh']]
def far(l, p, dmin): return all(np.hypot(*(p - o_)) >= dmin for o_ in objs(l))
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def gen(r):
    y0 = U(r, 200, 560); v = U(r, 220, 320); Fu = 0.6
    l = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, W_, H_), fuel=Fu, margin=160.0, vmax=500.0, planets=[], turret=[], wind=[], bh=[], clouds=[])
    q, xy = tr(l, 0, 400, 0, maxf=400)
    # [1] 설치탄 바람 띠(일반 120): 생성 중엔 고정 띠(dep 표시)로 두고 끝에서 설치탄으로 바꿈
    k1 = int(r.integers(30, 80)); c1, d = perp_pt(xy, k1, U(r, -40, 40))
    if not inside(c1, 100): F(0); return None
    th = np.degrees(np.arctan2(d[1], d[0])) + (1 if r.random() < .5 else -1)*U(r, 40, 100)
    l['wind'] = [dict(p=(float(c1[0]), float(c1[1])), size=(round(U(r, 160, 230)), round(U(r, 80, 110))), ang=round(float(th), 2), dep=True)]
    LL = 0; q, xy = tr(l, 0, 400, 0, maxf=600)
    if q['wind_f'][0] <= 0 or (q['res'][0] != 0 and q['fr'][0] < k1 + 100): F(1); return None
    # [2] TGF 행성: 길 옆(영역 = 몸체 + 90), 그 곁에서 밀기
    ks = [k for k in range(k1 + 40, min(len(xy) - 2, k1 + 140)) if inside(xy[k], 110)]
    if not ks: F(2); return None
    k2 = ks[r.integers(len(ks))]; pG, _ = perp_pt(xy, k2, (1 if r.random() < .5 else -1)*U(r, 90, 140))
    if not inside(pG, 60) or not far(l, pG, 170): F(2); return None
    l['planets'].append(dict(p=(float(pG[0]), float(pG[1])), cls=0, ab='tgf', phase=round(U(r, 0, 4), 4)))
    A = max(0, k2 - int(r.integers(5, 40))); N = int(r.integers(12, 34)); l['fuel'] = round(N*U(r, 1.25, 1.6)/60, 2)
    q, xy = tr(l, LL, A, N, maxf=900); pass
    if q['res'][0] != 0 and q['fr'][0] < LL + A + N + 90: F(3); return None
    # [3] 태양풍 폭풍 띠(고정, 강화)
    ks = [k for k in range(A + N + 30, min(len(xy) - 2, A + N + 120)) if inside(xy[k], 110)]
    if not ks: F(4); return None
    k3 = ks[r.integers(len(ks))]; dd = xy[k3 + 1] - xy[k3 - 1]; c3 = xy[k3]
    if not far(l, c3, 150): F(4); return None
    l['wind'] = l['wind'][:1] + [dict(p=(float(c3[0]), float(c3[1])), size=(round(U(r, 170, 260), 1), round(U(r, 70, 100), 1)),
                      ang=round(float(np.degrees(np.arctan2(dd[1], dd[0])) + U(r, -60, 60)), 2), strong=True)]
    q, xy = tr(l, LL, A, N, maxf=1300); pass
    if (q['res'][0] != 0 and q['fr'][0] < LL + k3 + 70): F(5); return None
    # [4] 가스 구름 속 블랙홀
    ks = [k for k in range(k3 + 25, min(len(xy) - 2, k3 + 110)) if inside(xy[k], 110)]
    if not ks: F(6); return None
    k4 = ks[r.integers(len(ks))]; pB, _ = perp_pt(xy, k4, (1 if r.random() < .5 else -1)*U(r, 150, 240))
    if not inside(pB, 90) or not far(l, pB, 170): F(6); return None
    l['bh'] = [(float(pB[0]), float(pB[1]))]; l['clouds'] = [dict(p=(float(pB[0]), float(pB[1])), r=round(U(r, 140, 190)))]
    q, xy = tr(l, LL, A, N, maxf=1500); pass
    nB = int(np.argmin(np.hypot(*(xy - pB).T)))
    if q['res'][0] != 0 and q['fr'][0] < LL + nB + 50: F(7); return None
    # [5] 용암 행성 곁 → Goal
    ks = [k for k in range(nB + 20, min(len(xy) - 2, nB + 100)) if inside(xy[k], 110)]
    if not ks: F(8); return None
    k5 = ks[r.integers(len(ks))]; pL, _ = perp_pt(xy, k5, (1 if r.random() < .5 else -1)*U(r, 100, 150))
    if not inside(pL, 70) or not far(l, pL, 190): F(8); return None
    l['planets'].append(dict(p=(float(pL[0]), float(pL[1])), cls=1, ab='fire', strong=True))
    q, xy = tr(l, LL, A, N, maxf=1700); pass
    if q['res'][0] != 0 and q['fr'][0] < LL + k5 + 50: F(9); return None
    ks = [g for g in range(k5 + 20, min(len(xy), k5 + 90)) if inside(xy[g], 80)]
    if not ks: F(9); return None
    G = xy[ks[r.integers(len(ks))]]
    if not far(l, G, 120): F(9); return None
    l['G'] = (float(G[0]), float(G[1]))
    w = l['wind'].pop(0); c1 = np.array(w['p'])
    for _ in range(30):
        rch = U(r, 140, 200); ga = U(r, 0, 2*np.pi); pT = c1 - np.array([np.cos(ga), np.sin(ga)])*rch
        if inside(pT, 40) and min(np.hypot(*(xy - pT).T)) >= 70 and far(l, pT, 110): break
    else: F(10); return None
    l['turret'] = [dict(kind='deploy', p=(float(pT[0]), float(pT[1])), aim=round(float(np.degrees(ga)), 2), reach=round(rch, 1), period=PER,
                        phase=round(U(r, 0, 12), 2), dep=dict(kind='wind', size=list(w['size']), ang=w['ang'], acc=120.0))]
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
            print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't137g_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
