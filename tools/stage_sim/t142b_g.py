# T142b Stage 112 생성기(t142a_g 격자 + t137b_g 펄서·웜홀): 펄서 꺼짐 출발 → 원본 블랙홀 곁 → 밀기 1(틈 박자) →
#  초대질량 블랙홀 고리 틈으로 깊게 스침 → 반사판 → 웜홀 → 밀기 2(출구 뒤 길이) → 행성 L 곁 → Goal.
#  밀기 1 [L+A1, L+A1+N1), 밀기 2 [B1+G, B1+G+N2). 펄서 박자 = 고리 반주기 180f → 출발 L 격자 0..179.
# python t142b_g.py <seed> <secs> → t142b_g_<seed>.json  (sim36, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, numpy as np, sim36
from scipy.ndimage import distance_transform_edt
W_, H_ = 1440, 756
PER = 180
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def tk(l): return int(l['fuel']*60)
KEYS = (('res', np.int8, 'res'), ('used', np.float32, 'used'), ('wp', bool, 'warped'), ('bo', np.int16, 'bounces'),
        ('got', bool, 'got'), ('fr', np.int16, 'fr'))
def axes(l, st):
    sL, sA, sN, sG, sM = st
    return (np.arange(0, PER, sL), np.arange(0, int(os.environ.get('AMAX', 150)), sA), np.arange(0, tk(l) + 3, sN),
            np.arange(0, int(os.environ.get('GMAX', 360)), sG), np.arange(0, tk(l) + 3, sM))
def lattice(l, st=(6, 6, 3, 12, 3), **kw):
    ax = axes(l, st); LS = ax[0]
    g = np.meshgrid(*ax[1:], indexing='ij'); a1, n1, gg, n2 = (x.ravel() for x in g); sh = tuple(len(x) for x in ax)
    out = {k: np.zeros(sh, t) for k, t, _ in KEYS}
    for i, L in enumerate(LS):
        A = L + a1; B = A + n1; A2 = B + gg; B2 = A2 + n2
        q = sim36.run(l, A, B, A2=A2, B2=B2, L=int(L), maxf=int(L) + 1500, **kw)
        for k, t, s in KEYS: out[k][i] = np.asarray(q[s]).reshape(sh[1:])
    return ax, out
def depth(M, st):
    if not M.any(): return 0.0
    M = np.pad(M, ((0, 0),)*4 + ((0, 1),))
    return float(distance_transform_edt(M, sampling=st).max())
def goodmask(o, W): return W & o['wp'] & ((o['bo'] > 0) if os.environ.get('NEEDBO') else True)
def variant(l, what):
    q = copy.deepcopy(l)
    if what == 'sm_down': [h.update(item='gravity_down') for h in q['smbh']]  # 지름길: ×0.5, 고리 그대로
    elif what == 'sm_plain': [h.update(item='ability_off') for h in q['smbh']]  # 원본 블랙홀(고리 없음)
    elif what == 'pu_off': q['pulsar'] = [dict(q['pulsar'][0], item='gravity_off')]
    elif what == 'no_bh': q['bh'] = []
    elif what == 'no_refl': q['refl'] = []
    return q
def idle_any(l, step=1):
    Ls = np.arange(0, PER, step)
    return any(sim36.run(l, [L], [L], L=int(L), maxf=int(L) + 1500)['res'][0] == 1 for L in Ls)
def evals(l, st=None):
    st = st or tuple(int(x) for x in os.environ.get('ST', '9,8,4,15,4').split(','))
    if idle_any(l, 3): return None
    ax, o = lattice(l, st); W = o['res'] == 1
    if W.sum() < 30: return None
    good = goodmask(o, W) & ~W[:, :, :, :, :1] & ~W[:, :, :1]  # 밀기 둘 다 필요
    s = dict(W=int(W.sum()), G=int(good.sum()))
    if s['G'] == 0: return None
    s['Lw'] = round(float(good.any(axis=(1, 2, 3, 4)).mean()), 3)
    s['gf'] = round(float(good.sum()/W.sum()), 3)
    s['hold'] = round(float((good & (o['used'] > 0.97)).sum()/good.sum()), 3)
    s['d'] = round(depth(good, st), 1)
    s['sd'] = s['pl'] = -1.0
    if s['d'] >= float(os.environ.get('DMIN', 5)):
        q = variant(l, 'sm_down')
        if idle_any(q, 3): s['idle_sd'] = True; s['sd'] = 0.0
        else:
            o3 = lattice(q, st)[1]; W3 = o3['res'] == 1
            s['sd'] = round(float(goodmask(o3, W3).any(axis=(1, 2, 3, 4)).mean()), 3)  # 약화 때 창
        W4 = lattice(variant(l, 'sm_plain'), st)[1]['res'] == 1
        s['pl'] = round(float((W4 & good).sum()/good.sum()), 3)  # 원본 블랙홀이어도 남는 좋은 승리
        W5 = lattice(variant(l, 'no_refl'), st)[1]['res'] == 1; s['nr'] = round(float((W5 & good).sum()/good.sum()), 3)
        s['bo'] = round(float((good & (o['bo'] > 0)).sum()/good.sum()), 3)
    s['score'] = 0.0
    if s['pl'] >= 0:
        s['score'] = s['d']**2/36 * np.log1p(s['G']) * min(1.0, s['Lw']/0.15) * max(0.05, 1 - 5*max(0, s['Lw'] - 0.38)) \
            * max(0.1, min(1.0, (s['sd'] - s['Lw'])/0.1)) * (1.1 - s['pl']) * (1.2 - s['nr']) * (0.05 + s['bo']) * (0.2 + s['gf']) * (1 - 0.8*s['hold'])
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def objs(l):
    o = [np.array(p['p']) for p in l['planets']] + [np.array(h) for h in l['bh']] + [np.array(p['p']) for p in l['pulsar']]
    o += [np.array(r['p']) for r in l.get('refl', [])] + [np.array(w['p']) for w in l.get('worm', [])]
    return o
def far(l, p, dmin): return all(np.hypot(*(p - o_)) >= dmin for o_ in objs(l)) and all(np.hypot(*(p - np.array(h['p']))) >= 180 + dmin*0.5 for h in l['smbh'])
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def side(r): return 1 if r.random() < .5 else -1
def tr(l, L, A, N, A2=0, N2=0, maxf=1500):
    q = sim36.run(l, [L + A], [L + A + N], A2=[L + A2], B2=[L + A2 + N2], L=L, maxf=L + maxf, trace=True)
    return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
def alive(q, xy, n): return q['res'][0] in (0, 1) or len(xy) > n
def gen(r):
    v = U(r, 150, 230); y0 = U(r, 200, H_ - 200); va = np.radians(U(r, -15, 15))
    l = dict(ship=(90.0, round(y0, 1)), v0=(round(v*np.cos(va), 2), round(v*np.sin(va), 2)), wb=(0, 0, W_, H_), fuel=round(U(r, 0.5, 0.9), 2),
             margin=160.0, vmax=float(int(U(r, 480, 620)/20)*20), planets=[], bh=[], smbh=[], refl=[], worm=[])
    on = round(U(r, 1.2, 1.8), 2); off = round(3.0 - on, 2); ph = round(U(r, 0, 3.0), 2)
    px_, po_, sg = U(r, 220, 420), U(r, 160, 260), side(r)
    if not inside((px_, y0 + sg*po_), 40): sg = -sg
    l['pulsar'] = [dict(p=(round(px_, 1), round(y0 + sg*po_, 1)), on=on, off=off, phase=ph)]
    if not inside(l['pulsar'][0]['p'], 40): F(0); return None
    L0 = int((round(on*60) - round(ph*60)) % PER)  # 꺼짐 시작
    A1 = int(r.integers(0, 120)); N1 = int(U(r, 0.3, 0.75)*tk(l))
    q, xy = tr(l, L0, A1, N1, maxf=500)
    # [2] 원본 블랙홀: 밀기 1 길 x 380~650 옆 (새총 스침), 여러 번 시도
    ks = [k for k in range(len(xy)) if 380 < xy[k][0] < 650 and inside(xy[k], 60)]
    if not ks: F(1); return None
    for _ in range(8):
        k = ks[r.integers(len(ks))]; o_ = U(r, float(os.environ.get("BO0", 200)), float(os.environ.get("BO1", 320))); sg = side(r)
        pb, _ = perp_pt(xy, k, sg*o_)
        if not inside(pb, 80): pb, _ = perp_pt(xy, k, -sg*o_)
        if not inside(pb, 80): continue
        l['bh'] = [(round(float(pb[0]), 1), round(float(pb[1]), 1))]
        q2, x2 = tr(l, L0, A1, N1, maxf=700)
        if alive(q2, x2, A1 + N1 + 120) and np.hypot(*(x2 - pb).T).min() < 300: q, xy = q2, x2; break
    else: F(2); return None
    if not alive(q, xy, A1 + N1 + 120): F(3); return None
    kb = int(np.argmin(np.hypot(*(xy - pb).T)))
    # [2] 초대질량: 밀기 1 뒤 길 x 650~1050 옆 90~160 → 고리 안으로 깊게 스침. 틈 위상을 훑어 사는 것
    ks = [k for k in range(kb + 10, len(xy)) if 520 < xy[k][0] < 1250 and inside(xy[k], 40)]
    if not ks: F(4); return None
    okp = []
    for k in r.choice(ks, min(int(os.environ.get('NK', 1)), len(ks)), replace=False):
        for off in np.arange(120, 400, 35):
            for sg in (-1, 1):
                ps, _ = perp_pt(xy, int(k), sg*(off + U(r, 0, 35))); l['smbh'] = []
                if not inside(ps, 150) or not far(l, ps, 300): continue
                l['smbh'] = [dict(p=(round(float(ps[0]), 1), round(float(ps[1]), 1)), phase=0.0)]
                for phd in range(int(r.integers(0, 18)), 180, 18):
                    l['smbh'][0]['phase'] = float(phd); q2, x2 = tr(l, L0, A1, N1, maxf=900)
                    if alive(q2, x2, int(k) + 150):
                        dd = np.hypot(*(x2 - ps).T); kn = int(np.argmin(dd))
                        ex = [j for j in range(kn, len(x2)) if dd[j] > 230]
                        if dd[kn] < 170 and ex: okp.append((l['smbh'][0]['p'], phd, ex[0]))
    if not okp: F(5); return None
    sp, phd, ke = okp[r.integers(len(okp))]; l['smbh'] = [dict(p=sp, phase=float(phd))]; ps = np.array(sp)
    return tail(l, r, L0, A1, N1, ke)
def tail(l, r, L0, A1, N1, ke):
    q, xy = tr(l, L0, A1, N1, maxf=1100); n = len(xy) - 2
    # [3] 반사판: 고리 밖 길 위, 꺾임 35~80° (다시 시도)
    base = copy.deepcopy(l); xy0 = xy; n0 = n
    ks = [j for j in range(ke + 3, min(n0, ke + 200)) if inside(xy0[j], 70) and far(l, xy0[j], 110)]
    if not ks: F(6); return None
    for _ in range(8):
        l = copy.deepcopy(base)
        j = ks[r.integers(len(ks))]; d = xy0[j + 1] - xy0[j - 1]; d = d/np.hypot(*d); phi = side(r)*np.radians(U(r, float(os.environ.get('PH0', 70)), float(os.environ.get('PH1', 130))))
        d2 = np.array([d[0]*np.cos(phi) - d[1]*np.sin(phi), d[0]*np.sin(phi) + d[1]*np.cos(phi)]); ax_ = d + d2
        c = xy0[j] + d*6
        l['refl'] = [dict(p=(round(float(c[0]), 1), round(float(c[1]), 1)), ang=round(float(np.arctan2(ax_[1], ax_[0]) % np.pi), 3), len=round(U(r, 140, 220), 1))]
        q, xy = tr(l, L0, A1, N1, maxf=1100); n = len(xy) - 2
        if q['bounces'][0] >= 1 and alive(q, xy, j + 80): break
    else: F(7); return None
    # [3] 웜홀 입구: 반사판 뒤 길 위, 출구는 멀리 (다시 시도)
    ks = [m for m in range(j + 20, min(n, j + 200)) if inside(xy[m], 70) and far(l, xy[m], 120)]
    if not ks: F(8); return None
    for _ in range(30):
        W1 = xy[ks[r.integers(len(ks))]]; W2 = np.array([U(r, 150, 1290), U(r, 100, 656)])
        if float(np.hypot(*(xy0[ke:] - W1).T).min()) < float(os.environ.get('NRD', 110)): continue  # 반사판 없는 길에서 먼 입구
        if np.hypot(*(W2 - W1)) >= 350 and far(l, W2, 200): break
    else: F(8); return None
    l['worm'] = [dict(p=(round(float(W1[0]), 1), round(float(W1[1]), 1)), partner=1, off=(0.0, 0.0)),
                 dict(p=(round(float(W2[0]), 1), round(float(W2[1]), 1)), partner=0, off=(0.0, 0.0))]
    q, xy = tr(l, L0, A1, N1, maxf=1300); n = len(xy) - 2
    if not q['warped'][0]: F(9); return None
    w0 = int(np.argmin(np.hypot(*(xy - W2).T)))
    base = copy.deepcopy(l)
    for _ in range(12):
        l = copy.deepcopy(base)
        A2 = w0 + int(U(r, 0, 30)); N2 = max(4, int(U(r, 0.5, 1.0)*(tk(l) - N1)))
        q, xy = tr(l, L0, A1, N1, A2, N2, maxf=1500); n = len(xy) - 2
        if not alive(q, xy, A2 + 100): F(10); continue
        ks = [m for m in range(A2 + N2 // 2, min(n, A2 + 200)) if inside(xy[m], 80)]
        if not ks: F(11); continue
        kw_ = [i_ for i_ in range(len(xy)) if np.hypot(*(xy[i_] - W1)) < 30]; pre = xy[:kw_[0]] if kw_ else xy[:1]
        m = ks[r.integers(len(ks))]; pL, _ = perp_pt(xy, m, side(r)*U(r, 110, 180))
        if not inside(pL, 80) or not far(l, pL, 200): F(11); continue
        l['planets'].append(dict(p=(round(float(pL[0]), 1), round(float(pL[1]), 1)), cls=2))
        q, xy = tr(l, L0, A1, N1, A2, N2, maxf=1500); n = len(xy) - 2
        qb, xb = tr(l, L0, A1, N1, A2, 0, maxf=1500)  # 밀기 2 없는 길에서 먼 Goal
        nb = int(np.argmin(np.hypot(*(xy - pL).T)))
        kg = [g for g in range(nb + 15, min(n, nb + 300)) if inside(xy[g], 60) and far(l, xy[g], 100)
              and (float(np.hypot(*(xb - xy[g]).T).min()) if len(xb) else 999.0) > 80
              and float(np.hypot(*(pre - xy[g]).T).min()) > float(os.environ.get('PRE', 220))]
        if not kg: F(12); continue
        G = xy[kg[r.integers(len(kg))]]; l['G'] = (round(float(G[0]), 1), round(float(G[1]), 1)); break
    else: return None
    ax, o = lattice(l, (18, 15, 6, 30, 6)); W = o['res'] == 1
    if not goodmask(o, W).any(): F(13); return None
    return l

if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, ev=0)
    while time.time() - t0 < secs:
        st['tries'] += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; s = evals(l)
        if not s: print('none', flush=True); continue
        st['ev'] += 1; print(round(time.time() - t0), s, flush=True)
        if s['score'] > 0:
            import t142b_rob; rb = t142b_rob.robust_best(l, int(os.environ.get('RK', 120)))
            if rb: s.update(rb); s['score2'] = s['score'] * min(1.0, rb['rb']/6)**2 * (1.0 if rb['dS'] < 170 else 0.3); print('  rob', rb, s['score2'], flush=True)
            else: s['score2'] = 0.0
            best.append((s, l)); best.sort(key=lambda o: -o[0].get('score2', 0)); json.dump(best[:15], open(f't142b_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
