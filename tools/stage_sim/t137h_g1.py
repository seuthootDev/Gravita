# T137h Stage 108 본 맵 1 생성기(sim35, t137f_g 틀): 출발 → (웜홀 입구 자리 WE, 본 맵 1엔 윤곽) → 레이저 둘(첫 길을 비스듬히 가로지름)
#  → 밀리초 펄서 곁 밀기 [L+A, L+A+N) → 태양풍 폭풍 띠 → 주황 블랙홀(결과 17 CORE). 박자 240f.
# python t137h_g1.py <seed> <secs> → t137h_g1_<seed>.json
import sys, os, json, time, copy, numpy as np, sim35
from scipy.ndimage import distance_transform_edt
W_, H_ = 1600, 756
PER = 240
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def nmax(l): return int(np.ceil(l['fuel']*60)) + 2
def tr(l, L, A, N, maxf=1200):
    q = sim35.run(l, [L + A], [L + A + N], L=L, maxf=L + maxf, trace=True); return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
AMAX = int(os.environ.get('AMAX', 120))
def lattice(l, st=(3, 4, 2)):
    LS = np.arange(0, PER, st[0]); AS = np.arange(0, AMAX, st[1]); NS = np.arange(0, nmax(l) + 1, st[2])
    a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel(); sh = (len(LS), len(AS), len(NS))
    R = np.zeros(sh, np.int8); CF = np.zeros(sh, np.int32)
    for i, L in enumerate(LS):
        q = sim35.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + 1100); R[i] = q['res'].reshape(sh[1:]); CF[i] = q['core_f'].reshape(sh[1:])
    return (LS, AS, NS), R, CF
def variant(l, what):
    q = copy.deepcopy(l)
    if what == 'ms_off': [p.update(item='ability_off') for p in q['pulsar']]
    elif what == 'no_ms': q['pulsar'] = []
    elif what == 'sw_off': [w.update(item='ability_off') for w in q['wind']]
    elif what == 'no_sw': q['wind'] = []
    elif what == 'las_off': [t.update(item='ability_off') for t in q['turret']]
    return q
def depth(M, st):
    if not M.any(): return 0.0
    return float(distance_transform_edt(np.pad(M, ((0, 0), (0, 0), (0, 1))), sampling=st).max())
def evals(l, st=(3, 4, 2)):
    ax, R, CF = lattice(l, st); W = R == 17
    if W.sum() < 30: F('few'); return None
    idl = W[..., 0].any(1); W = W & ~idl[:, None, None]
    s = dict(idle=int(idl.sum()), W=int(W.sum()), Lw=round(float(W.any(axis=(1, 2)).mean()), 3), d=round(depth(W, st), 1))
    s['hold'] = round(float(W[..., -1].sum()/W.sum()), 3)
    s['ms'] = s['sw'] = 1.0
    if s['d'] >= 3 and s['Lw'] <= 0.6:
        W2 = lattice(variant(l, 'ms_off'), st)[1] == 17; s['ms'] = round(float((W2 & W).sum()/W.sum()), 3); s['ms_idle'] = bool(W2[..., 0].any())
        W3 = lattice(variant(l, 'sw_off'), st)[1] == 17; s['sw'] = round(float((W3 & W).sum()/W.sum()), 3); s['sw_idle'] = bool(W3[..., 0].any())
    lw = s['Lw']
    s['score'] = float(np.exp(-0.7*s['idle']))*(1.1 - s['ms'])*(1.1 - s['sw'])*min(s['d'], 8)**2/16*np.log1p(s['W'])*(1 - s['hold']) \
        * (1.0 if 0.2 <= lw <= 0.4 else max(0.02, 1 - 6*abs(lw - 0.3)))
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def objs(l):
    return [np.array(t['p']) for t in l['turret']] + [np.array(p['p']) for p in l['pulsar']] + [np.array(w['p']) for w in l['wind']]
def far(l, p, dmin): return all(np.hypot(*(p - o_)) >= dmin for o_ in objs(l))
def C(l): return dict(l, turret=[dict(t, item='ability_off') for t in l['turret']])
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def laser_on(l, r, xy, k):
    c = xy[k]; d = xy[k + 1] - xy[k - 1]; d = d/np.hypot(*d); th = np.radians(U(r, 15, 60))*(1 if r.random() < .5 else -1)
    u = np.array([d[0]*np.cos(th) - d[1]*np.sin(th), d[0]*np.sin(th) + d[1]*np.cos(th)])
    if r.random() < .5: u = -u
    s = U(r, 70, 170); p = c - u*s
    if not inside(p, 40) or min(np.hypot(*(xy[:k + 80] - p).T)) < 32 or not far(l, p, 60): return None
    return dict(p=(float(p[0]), float(p[1])), kind='laser', aim=round(float(np.degrees(np.arctan2(u[1], u[0]))), 2),
                reach=round(s + U(r, 60, 160), 1), period=PER, phase=round(U(r, 0, 4), 2))
def gen(r):
    y0 = U(r, 180, 580); v = U(r, 200, 300); Fu = round(U(r, 0.4, 0.8), 2)
    l = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, W_, H_), fuel=Fu, margin=160.0, vmax=500.0, planets=[], pulsar=[], turret=[], wind=[])
    q, xy = tr(l, 0, 400, 0, maxf=400)
    k0 = int(r.integers(22, 40)); WE = xy[k0]
    for _ in range(2):
        k = int(r.integers(k0 + 12, k0 + 70)); t = laser_on(l, r, xy, k)
        if t is None: F(0); return None
        l['turret'].append(t)
    l['turret'][1]['phase'] = round((l['turret'][0]['phase'] + U(r, 0.4, 1.6)) % 4, 2)
    ks = [k for k in range(k0 + 40, min(len(xy) - 2, k0 + 140)) if inside(xy[k], 110)]
    if not ks: F(1); return None
    k2 = ks[r.integers(len(ks))]; pM, _ = perp_pt(xy, k2, (1 if r.random() < .5 else -1)*U(r, 70, 150))
    if not inside(pM, 60) or not far(l, pM, 120): F(1); return None
    l['pulsar'] = [dict(p=(float(pM[0]), float(pM[1])), on=1.0, off=1.0, phase=round(U(r, 0, 2), 2), strong=True)]
    A = max(0, k2 - int(r.integers(5, 45))); N = int(r.integers(8, max(9, int(Fu*60) - 2)))
    q, xy = tr(C(l), 0, A, N, maxf=900)
    if q['res'][0] != 0 and q['fr'][0] < A + N + 60: F(2); return None
    ks = [k for k in range(A + N + 15, min(len(xy) - 2, A + N + 110)) if inside(xy[k], 140)]
    if not ks: F(3); return None
    k4 = ks[r.integers(len(ks))]; dd = xy[k4 + 1] - xy[k4 - 1]; th = np.degrees(np.arctan2(dd[1], dd[0])) + U(r, 45, 100)*(1 if r.random() < .5 else -1); c4 = xy[k4]
    if not far(l, c4, 150): F(3); return None
    l['wind'] = [dict(p=(float(c4[0]), float(c4[1])), size=(round(U(r, 170, 260), 1), round(U(r, 70, 100), 1)), ang=round(float(th), 2), strong=True)]
    q, xy = tr(C(l), 0, A, N, maxf=1100)
    if q['wind_f'][0] <= 0 or (q['res'][0] != 0 and q['fr'][0] < k4 + 50): F(4); return None
    ks = [g for g in range(k4 + 25, min(len(xy), k4 + 120)) if inside(xy[g], 120)]
    if not ks: F(5); return None
    oh, _ = perp_pt(xy, ks[r.integers(len(ks))], U(r, -25, 25))
    if not far(l, oh, 150) or np.hypot(*(oh - WE)) < 300: F(5); return None
    for L in range(0, PER, 20):
        xy0 = tr(l, L, 0, 0, maxf=1100)[1]
        if min(np.hypot(*(xy0 - oh).T)) < float(os.environ.get('IDD', 150)): F(6); return None
    l['tess'] = dict(hole=[(float(oh[0]), float(oh[1]))], room=None, points=[])
    l['WE'] = (float(WE[0]), float(WE[1])); l['sol'] = [int(A), int(N)]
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
            print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't137h_g1_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
