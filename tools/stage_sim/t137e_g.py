# T137e Stage 105 퍼즐 생성기(t137c_g.py 틀): 태양 플레어 박자 출발 → 용암·액체질소 김 문 안 밀기 하나 [L+A, L+A+N)
#  → 밀기 중 마주 오는 급유선 캡슐(탱크보다 길게) → 가속 반사판 → 마그네타 곁 → 피날레 진입 원(= G, GR 60).
#  태양 period = 급유선 period = 300f → 출발 창 한 박자.
# python t137e_g.py <seed> <secs> → t137e_g_<seed>.json  (sim34, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, numpy as np, sim34
from scipy.ndimage import distance_transform_edt
W_, H_ = 1728, 756
PER = 300
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def per(l): return PER
def nmax(l): return int(np.ceil(l['fuel']*60*1.25)) + 2
def tr(l, L, A, N, maxf=1500, **kw):
    q = sim34.run(l, [L + A], [L + A + N], L=L, maxf=L + maxf, trace=True, **kw); return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
KEYS = (('res', np.int8, 'res'), ('used', float, 'used'), ('bo', np.int8, 'bounces'), ('steam', np.int16, 'steam_f'), ('frost', np.int16, 'frost_f'),
        ('cap', np.int8, 'cap_n'), ('mgr', np.int16, 'mgr_f'), ('got', bool, 'got'), ('fr', np.int32, 'fr'), ('heat', float, 'peak_heat'))
AMAX = int(os.environ.get('AMAX', 120))
def lattice(l, st=(3, 4, 2), A=(0, AMAX), **kw):
    P = per(l); LS = np.arange(0, P, st[0]); AS = np.arange(A[0], A[1], st[1]); NS = np.arange(0, nmax(l) + 1, st[2])
    a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel(); sh = (len(LS), len(AS), len(NS))
    out = {k: np.zeros(sh, t) for k, t, _ in KEYS}
    for i, L in enumerate(LS):
        q = sim34.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + 1500, **kw)
        for k, t, s in KEYS: out[k][i] = np.asarray(q[s]).reshape(sh[1:])
    return (LS, AS, NS), out
def depth(M, st):
    if not M.any(): return 0.0
    M = np.pad(M, ((0, 0), (0, 0), (0, 1)))
    return float(distance_transform_edt(M, sampling=st).max())
def variant(l, what):
    q = copy.deepcopy(l)
    if what == 'strong_off': [p.update(item='ability_off') for p in q['planets'] if p.get('strong')]
    elif what == 'lava_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'fire']
    elif what == 'ln2_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'ice']
    elif what == 'no_lava': q['planets'] = [p for p in q['planets'] if p.get('ab') != 'fire']
    elif what == 'no_ln2': q['planets'] = [p for p in q['planets'] if p.get('ab') != 'ice']
    elif what == 'mag_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'magnetar']
    elif what == 'no_mag': q['planets'] = [p for p in q['planets'] if p.get('ab') != 'magnetar']
    elif what == 'refl_plain': [r.update(item='ability_off') for r in q['refl']]
    elif what == 'no_refl': q['refl'] = []
    elif what == 'no_tanker': q['turret'] = []
    elif what == 'sun_calm': q['sun'] = [dict(s, period=0) for s in q['sun']]
    elif what == 'sun_down': q['sun'] = [dict(s, item='gravity_down') for s in q['sun']]
    return q
def idle_any(l, step=1):
    return any(sim34.run(l, [L], [L], L=int(L), maxf=int(L) + 1500)['res'][0] == 1 for L in range(0, per(l), step))
def goodmask(o, G): return G & (o['bo'] >= 1) & (o['steam'] > 0)
def evals(l, st=(3, 4, 2)):
    if idle_any(l, 3): return None
    ax, o = lattice(l, st); W = o['res'] == 1
    if W.sum() < 30: return None
    G = W & ~W[..., :1] & ~W[..., -1:]
    good = goodmask(o, G)
    s = dict(W=int(W.sum()), G=int(good.sum()))
    s['Lw'] = round(float(good.any(axis=(1, 2)).mean()), 3); s['hold'] = round(float(W[..., -1].sum()/max(W.sum(), 1)), 3)
    s['gf'] = round(float(good.sum()/W.sum()), 3); s['fuel_ok'] = round(float((good & (o['used'] <= 0.9)).sum()/max(good.sum(), 1)), 3)
    s['byp'] = round(float((W & ~good).sum()/max(W.sum(), 1)), 3)
    s['d'] = round(depth(good, st), 1)
    s['rkeep'] = 1.0; s['ckeep'] = 1.0; s['sav'] = 0.0
    if s['d'] >= float(os.environ.get('DMIN', 3)):
        W2 = lattice(variant(l, 'strong_off'), st)[1]['res'] == 1; s['rkeep'] = round(float((W2 & good).sum()/max(good.sum(), 1)), 3)
        q = variant(l, 'mag_off')
        if not idle_any(q, 6):
            W3 = lattice(q, st)[1]['res'] == 1; s['sav'] = round(float((W3 & ~W).sum()/max(good.sum(), 1)), 3)
    s['score'] = (1.1 - s['rkeep']) * max(0.2, min(1.0, s['sav']/0.2)) * s['d'] * np.log1p(s['G']) \
        * max(0.05, 1 - float(os.environ.get('LWK', 5))*max(0, s['Lw'] - float(os.environ.get('LWT', 0.38)))) * min(1.0, s['Lw']/0.15) * (0.2 + s['gf']) \
        * float(np.exp(-float(os.environ.get('BYPK', 3))*s['byp'])) * s['fuel_ok'] * (1 - s['hold'])
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def objs(l):
    o = [np.array(p['p']) for p in l['planets']] + [np.array(r['p']) for r in l['refl']] + [np.array(t['p']) for t in l['turret']] + [np.array(s['p']) for s in l['sun']]
    return o
def far(l, p, dmin): return all(np.hypot(*(p - o_)) >= dmin for o_ in objs(l))
ZB = {0: 40.0, 1: 50.0, 2: 62.0}
def zone(p): return (ZB[p['cls']] + (80.0 if p['ab'] == 'fire' else 60.0))*(1.3 if p.get('strong') else 1.0)
def C(l): return dict(l, sun=[dict(s, period=0) for s in l['sun']])  # 생성 중엔 플레어 끔(L 0이 플레어에 걸리지 않게)
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def gen(r):
    y0 = U(r, 90, 170); v = U(r, 300, 360); Fu = round(U(r, 0.3, 0.7), 2)
    l = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, W_, H_), fuel=Fu, margin=160.0, vmax=600.0, planets=[], refl=[], turret=[], sun=[], GR=60.0)
    # 태양: 출발 직선 아래, 지나며 아래로 꺾임(잔잔 코로나 밖 · 플레어 안)
    xs = U(r, 370, 480)
    l['sun'] = [dict(p=(xs, y0 + U(r, 185, 235)), period=5.0, on=round(U(r, 2.3, 3.3), 2), phase=0.0)]
    lc = dict(l, sun=[dict(l['sun'][0], period=0)])
    q, xy = tr(lc, 0, 400, 0, maxf=400)
    dS = np.hypot(*(xy - np.array(l['sun'][0]['p'])).T); k0 = int(np.argmin(dS))
    if not (112 < dS[k0] < 162) or not inside(l['sun'][0]['p'], 60) or (q['res'][0] != 0 and q['fr'][0] < k0 + 90): F(0); return None
    # 김 문: 태양을 지난 뒤 길 양쪽에 용암 S · 액체질소 S
    ks = [k for k in range(k0 + 25, min(len(xy) - 2, k0 + 160)) if inside(xy[k], 130) and xy[k][1] < 520 and np.hypot(*(xy[k] - np.array(l['sun'][0]['p']))) > 230]
    if not ks: F(1); return None
    k = ks[r.integers(len(ks))]; c = xy[k]; d = xy[min(k + 1, len(xy) - 1)] - xy[k - 1]; d = d/np.hypot(*d)
    cf = int(r.integers(0, 2)); ci = int(r.integers(0, 2)); pf = dict(cls=cf, ab='fire', strong=True); pi = dict(cls=ci, ab='ice', strong=True)
    rF, rI = zone(pf), zone(pi); w = U(r, 22, 60); th = U(r, -0.25, 0.25); nrm = np.array([-d[1], d[0]]); ax_ = nrm*np.cos(th) + d*np.sin(th)
    sg = 1 if r.random() < .5 else -1; m = c + ax_*U(r, -0.35*w, 0.35*w)
    pL = m + sg*ax_*(rF - w/2); pI = m - sg*ax_*(rI - w/2)
    if not (inside(pL, 60) and inside(pI, 60)) or not far(l, pL, 200) or not far(l, pI, 200): F(1); return None
    pf['p'] = (float(pL[0]), float(pL[1])); pi['p'] = (float(pI[0]), float(pI[1])); l['planets'] += [pf, pi]
    q, xy = tr(C(l), 0, 600, 0, maxf=600)
    if q['steam_f'][0] <= 0: F(2); return None
    A = max(0, k - int(r.integers(0, 10))); N = int(r.integers(14, 50)); l['fuel'] = round(N*U(r, 1.15, 1.5)/60, 2)
    q, xy = tr(C(l), 0, A, N, maxf=800)
    if q['res'][0] in (2, 3, 7, 8, 10) and q['fr'][0] < A + N + 30: F(3); return None
    q, xy = tr(C(l), 0, A, N, maxf=900)
    # 가속 반사판: 밀기 뒤
    ks = [k2 for k2 in range(A + N + 3, min(len(xy) - 2, A + N + 120)) if inside(xy[k2], 70)]
    if not ks: F(6); return None
    k2 = ks[r.integers(len(ks))]; c = xy[k2]; dd = xy[k2 + 1] - xy[k2 - 1]; th = np.arctan2(dd[1], dd[0])
    if not all(np.hypot(*(c - np.array(p['p']))) >= 120 for p in l['planets'] + l['sun']): F(6); return None
    tgt = np.array([U(r, 950, 1300), U(r, 380, 680)]) - c
    phi = U(r, 1.2, 2.3); phi = phi if (np.cos(th + phi)*tgt[0] + np.sin(th + phi)*tgt[1] > np.cos(th - phi)*tgt[0] + np.sin(th - phi)*tgt[1]) else -phi
    l['refl'] = [dict(p=(float(c[0]), float(c[1])), ang=float(th + phi/2), len=round(U(r, 110, 160), 1), boost=True)]
    q, xy = tr(C(l), 0, A, N, maxf=1100)
    if q['bounces'][0] < 1 or (q['res'][0] != 0 and q['fr'][0] < q['bounce_f'][0] + 110): F(7); return None
    b1 = int(q['bounce_f'][0])
    # 마그네타: 판 뒤 곁(바깥으로 꺾이게 — spin은 무작위, 살아남는 것만)
    ks = [k3 for k3 in range(b1 + 20, min(len(xy) - 2, b1 + 120)) if inside(xy[k3], 100)]
    if not ks: F(8); return None
    k3 = ks[r.integers(len(ks))]; pM, _ = perp_pt(xy, k3, (1 if r.random() < .5 else -1)*U(r, 95, 140))
    if not inside(pM, 70) or not far(l, pM, 170) or pM[0] > 1300: F(8); return None
    l['planets'].append(dict(p=(float(pM[0]), float(pM[1])), cls=0, ab='magnetar', spin=int(r.choice([-1, 1])), phase=round(U(r, 0, 5), 2)))
    q, xy = tr(C(l), 0, A, N, maxf=1300)
    nM = int(np.argmin(np.hypot(*(xy - pM).T)))
    if q['res'][0] not in (0, 1) and q['fr'][0] < nM + 60: F(9); return None
    ks = [g for g in range(nM + 25, min(len(xy), nM + 150)) if inside(xy[g], 90) and 950 < xy[g][0] < 1400 and xy[g][1] > 300]
    if not ks: F(10); return None
    G = xy[ks[r.integers(len(ks))]]
    if not far(l, G, 120): F(10); return None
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
            print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't137e_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
