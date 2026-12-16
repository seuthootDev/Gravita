# T137c Stage 103 생성기(t137b_g.py 틀): 밀기 하나 [L+A, L+A+N) → 가속 반사판 두 장(×1.2 ×1.2) → 행성 M 휨 → 은하수 길 → FRB 파면 → 붉은 요정 → Goal.
#  봉인탄 포대가 밀기 자리를 가로질러 쏨(맞으면 잠김 = 밀기 끊김). 포대 period = FRB 박자 180f → 출발 창 한 박자.
# python t137c_g.py <seed> <secs> → t137c_g_<seed>.json  (sim34, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, numpy as np, sim34
from scipy.ndimage import distance_transform_edt
W_, H_ = 1440, 756
PER = 180
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def per(l): return PER
def nmax(l): return int(np.ceil(l['fuel']*60*1.6))
def tr(l, L, A, N, maxf=1500, **kw):
    q = sim34.run(l, [L + A], [L + A + N], L=L, maxf=L + maxf, trace=True, **kw); return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
KEYS = (('res', np.int8, 'res'), ('used', float, 'used'), ('bo', np.int8, 'bounces'), ('board', np.int16, 'board_f'), ('frb', np.int8, 'frb_n'),
        ('spr', np.int16, 'sprite_f'), ('seal', np.int8, 'seal_n'), ('got', bool, 'got'), ('fr', np.int32, 'fr'), ('heat', float, 'peak_heat'))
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
    if what == 'refl_plain': [r.update(item='ability_off') for r in q['refl']]
    elif what == 'seal_off': [t.update(item='ability_off') for t in q['turret']]
    elif what == 'no_seal': q['turret'] = []
    elif what == 'frb_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'frb']
    elif what == 'no_frb': q['planets'] = [p for p in q['planets'] if p.get('ab') != 'frb']
    elif what == 'spr_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'sprite']
    elif what == 'no_spr': q['planets'] = [p for p in q['planets'] if p.get('ab') != 'sprite']
    elif what == 'no_rail': q['rail'] = []
    elif what == 'no_M': q['planets'] = [p for p in q['planets'] if p.get('ab')]
    elif what == 'M_down': [p.update(item='gravity_down') for p in q['planets'] if not p.get('ab')]
    return q
def idle_any(l, step=1):
    return any(sim34.run(l, [L], [L], L=int(L), maxf=int(L) + 1500)['res'][0] == 1 for L in range(0, per(l), step))
def goodmask(o, G): return G & (o['bo'] >= 2) & (o['board'] >= 0) & (o['frb'] > 0)
def evals(l, st=(3, 4, 2)):
    if idle_any(l, 2): return None
    ax, o = lattice(l, st); W = o['res'] == 1
    if W.sum() < 30: return None
    G = W & ~W[..., :1] & ~W[..., -1:]
    good = goodmask(o, G)
    s = dict(W=int(W.sum()), G=int(good.sum()))
    s['Lw'] = round(float(good.any(axis=(1, 2)).mean()), 3); s['hold'] = round(float(W[..., -1].sum()/max(W.sum(), 1)), 3)
    s['gf'] = round(float(good.sum()/W.sum()), 3); s['fuel_ok'] = round(float((good & (o['used'] <= 0.9)).sum()/max(good.sum(), 1)), 3)
    s['byp'] = round(float((G & ((o['bo'] < 2) | (o['board'] < 0))).sum()/max(G.sum(), 1)), 3)
    s['d'] = round(depth(good, st), 1)
    if s['d'] >= float(os.environ.get('DMIN', 3)):
        W2 = lattice(variant(l, 'refl_plain'), st)[1]['res'] == 1; s['rkeep'] = round(float((W2 & good).sum()/max(good.sum(), 1)), 3)
        q = variant(l, 'seal_off')
        if idle_any(q, 4): s['sav'] = 0.0
        else:
            W3 = lattice(q, st)[1]['res'] == 1; s['sav'] = round(float((W3 & ~W).sum()/max(good.sum(), 1)), 3)
    else: s['rkeep'] = 1.0; s['sav'] = 0.0
    s['score'] = (1.1 - s['rkeep']) * max(0.1, min(1.0, s['sav']/0.2)) * s['d'] * np.log1p(s['G']) \
        * max(0.05, 1 - float(os.environ.get('LWK', 5))*max(0, s['Lw'] - float(os.environ.get('LWT', 0.4)))) * min(1.0, s['Lw']/0.15) * (0.2 + s['gf']) \
        * float(np.exp(-float(os.environ.get('BYPK', 300))*s['byp'])) * s['fuel_ok'] * (1 - s['hold'])
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def objs(l):
    o = [np.array(p['p']) for p in l['planets']] + [np.array(r['p']) for r in l['refl']] + [np.array(t['p']) for t in l['turret']]
    if l['rail']: o += [np.array(l['rail'][0]['pts'][0]), np.array(l['rail'][0]['pts'][-1])]
    return o
def far(l, p, dmin): return all(np.hypot(*(p - o_)) >= dmin for o_ in objs(l))
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def gen(r):
    y0 = U(r, 200, 556); v = U(r, 120, 200); Fu = round(U(r, 0.35, 0.8), 2)
    l = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, W_, H_), fuel=Fu, margin=160.0, vmax=600.0, planets=[], refl=[], rail=[], turret=[])
    nm = nmax(l); A = int(r.integers(0, 50)); N = int(r.integers(10, max(12, nm//2)))
    q, xy = tr(l, 0, A, N, maxf=500)
    # 판 1
    ks = [k for k in range(A + N, len(xy)) if 330 < xy[k][0] < 620 and inside(xy[k], 120)]
    if not ks: F(0); return None
    k = ks[r.integers(len(ks))]; c = xy[k]; d = xy[k + 1] - xy[k - 1]; th = np.arctan2(d[1], d[0])
    phi = U(r, 0.8, 1.8); phi = phi if (np.sin(th + phi) * (H_/2 - c[1]) > 0) else -phi; ang = th + phi/2
    ln = U(r, 110, 170); l['refl'].append(dict(p=(float(c[0]), float(c[1])), ang=float(ang), len=round(ln, 1), boost=True))
    q, xy = tr(l, 0, A, N, maxf=800)
    if q['bounces'][0] < 1: F(1); return None
    b1 = int(q['bounce_f'][0]); ks = [k2 for k2 in range(b1 + 25, len(xy)) if inside(xy[k2], 70) and np.hypot(*(xy[k2] - c)) > 150]
    if not ks: F(2); return None
    k2 = ks[r.integers(min(len(ks), 60))]; c2 = xy[k2]; d = xy[k2 + 1] - xy[k2 - 1]; th = np.arctan2(d[1], d[0])
    phi = U(r, 0.8, 1.8); phi = phi if (np.cos(th + phi) * (W_*0.6 - c2[0]) + np.sin(th + phi) * (H_/2 - c2[1]) > np.cos(th - phi) * (W_*0.6 - c2[0]) + np.sin(th - phi) * (H_/2 - c2[1])) else -phi
    l['refl'].append(dict(p=(float(c2[0]), float(c2[1])), ang=float(th + phi/2), len=round(U(r, 110, 170), 1), boost=True))
    q, xy = tr(l, 0, A, N, maxf=1000)
    if q['bounces'][0] < 2: F(3); return None
    # 행성 M
    b2 = int(np.argmin(np.hypot(*(xy - c2).T)))
    ks = [k3 for k3 in range(b2 + 15, len(xy)) if inside(xy[k3], 100)]
    if not ks: F(4); return None
    k3 = ks[r.integers(min(len(ks), 60))]; pM, _ = perp_pt(xy, k3, (1 if r.random() < .5 else -1)*U(r, 100, 160))
    if not inside(pM, 70) or not far(l, pM, 120): F(4); return None
    l['planets'].append(dict(p=(float(pM[0]), float(pM[1])), cls=1))
    q, xy = tr(l, 0, A, N, maxf=1000)
    if q['res'][0] in (2, 3): F(5); return None
    nb = int(np.argmin(np.hypot(*(xy - pM).T)))
    ks = [g for g in range(nb + 15, min(len(xy), nb + 120)) if inside(xy[g], 110)]
    if not ks: F(6); return None
    g = ks[r.integers(len(ks))]; G0 = xy[g]; d = xy[g + 1] - xy[g - 1]; th = np.arctan2(d[1], d[0]) + U(r, -0.3, 0.3)
    cc = np.array([W_*0.65, H_/2]) - G0; turn = U(r, 0.2, 0.6)*(1 if (np.cos(th)*cc[1] - np.sin(th)*cc[0]) > 0 else -1)
    pts = [G0]
    for i in range(int(r.integers(3, 5))):
        pts.append(pts[-1] + U(r, 90, 140)*np.array([np.cos(th), np.sin(th)])); th += turn
    if not all(inside(p_, 50) for p_ in pts) or not far(l, pts[0], 120): F(7); return None
    if min(np.hypot(*(np.array(p_) - pM)) for p_ in pts) < 110: F(7); return None
    l['rail'] = [dict(pts=[(round(float(p_[0]), 1), round(float(p_[1]), 1)) for p_ in pts])]
    q, xy = tr(l, 0, A, N, maxf=1200)
    if q['board_f'][0] < 0 or q['exit_f'][0] < 0: F(8); return None
    ex = int(q['exit_f'][0])
    # FRB
    ks = [m for m in range(ex + 10, min(len(xy), ex + 90)) if inside(xy[m], 100)]
    if not ks: F(9); return None
    m = ks[r.integers(len(ks))]; pF, _ = perp_pt(xy, m, (1 if r.random() < .5 else -1)*U(r, 110, 170))
    if not inside(pF, 80) or not far(l, pF, 170): F(9); return None
    l['planets'].append(dict(p=(float(pF[0]), float(pF[1])), cls=0, ab='frb', phase=round(U(r, 0, 3), 2)))
    q, xy = tr(l, 0, A, N, maxf=1200)
    if q['frb_n'][0] < 1 or q['res'][0] in (2, 3): F(10); return None
    # 붉은 요정
    nF = int(np.argmin(np.hypot(*(xy - pF).T)))
    ks = [m2 for m2 in range(nF + 20, len(xy)) if inside(xy[m2], 120)]
    if not ks: F(11); return None
    m2 = ks[r.integers(min(len(ks), 80))]; sg = 1 if r.random() < .5 else -1; pS, _ = perp_pt(xy, m2, sg*U(r, 95, 140))
    if not inside(pS, 80) or not far(l, pS, 180): F(11); return None
    fan = float(np.degrees(np.arctan2(*(xy[m2] - pS)[::-1])))
    l['planets'].append(dict(p=(float(pS[0]), float(pS[1])), cls=0, ab='sprite', fan=round(fan, 1)))
    q, xy = tr(l, 0, A, N, maxf=1500)
    if q['res'][0] in (2, 3): F(12); return None
    nS = int(np.argmin(np.hypot(*(xy - pS).T)))
    ks = [g2 for g2 in range(nS + 25, len(xy)) if inside(xy[g2], 60)]
    if len(ks) < 10: F(13); return None
    G = xy[ks[r.integers(min(len(ks), 100))]]
    if not far(l, G, 110): F(13); return None
    l['G'] = (float(G[0]), float(G[1]))
    # 봉인탄 포대: 밀기 자리를 가로질러
    _, xy0 = tr(l, 0, A, N, maxf=A + N + 5)
    kp = int(r.integers(A, A + N)); pp = xy0[min(kp, len(xy0) - 1)]
    dist = U(r, 150, 240); pT, _ = perp_pt(xy0, min(kp, len(xy0) - 2), (1 if r.random() < .5 else -1)*dist)
    if not inside(pT, 50) or not far(l, pT, 110): F(14); return None
    aim = float(np.degrees(np.arctan2(*(pp - pT)[::-1])))
    l['turret'] = [dict(p=(float(pT[0]), float(pT[1])), kind='shell', aim=round(aim, 1), reach=round(dist + 60, 1), period=PER, phase=round(U(r, 0, 3), 2))]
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
            print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't137c_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
