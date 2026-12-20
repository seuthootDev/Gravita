# T147b Stage 122 퍼즐 생성기(t147a_g 틀): 원본 자이언트 기둥(출발 길) → 밀기 1 → 초거대 기둥(예고 30f) → 행성 L(중력건 ×1.5)
#  → 밀리초 펄서 곁 → 캐링턴 폭풍(드는 때로 휘는 방향) → 밀기 2 → 혜성 꼬리 사이 Goal.
#  밀기 1 [L+A1, L+A1+N1), 밀기 2 [L+A1+N1+G, +N2). PER 240(제트·건 240f, 캐링턴 반주기 60f, 밀리초 펄서 30f, 혜성 4초).
# python t147b_g.py <seed> <secs> → t147b_g_<seed>.json  (sim40, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, numpy as np, sim40
from scipy.ndimage import distance_transform_edt
W_, H_ = 1600, 756
PER = 240
MAXF = int(os.environ.get("MAXF", 1300))
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def nmax(l): return int(np.ceil(l['fuel']*60)) + 2
KEYS = (('res', np.int8, 'res'), ('used', np.float32, 'used'), ('geo', np.int16, 'geo_f'), ('gun', np.int16, 'gun_f'), ('got', bool, 'got'))
def axes(l, st):
    sL, sA, sN, sG, sM = st
    return (np.arange(0, PER, sL), np.arange(0, int(os.environ.get('AMAX', 120)), sA), np.arange(0, nmax(l) + 1, sN),
            np.arange(0, int(os.environ.get('GMAX', 240)), sG), np.arange(0, nmax(l) + 1, sM))
def lattice(l, st=(12, 6, 3, 10, 3), Ls=None, **kw):
    ax = list(axes(l, st))
    if Ls is not None: ax[0] = np.asarray(Ls)
    g = np.meshgrid(*ax[1:], indexing='ij'); a1, n1, gg, n2 = (x.ravel() for x in g); sh = tuple(len(x) for x in ax)
    out = {k: np.zeros(sh, t) for k, t, _ in KEYS}
    for i, L in enumerate(ax[0]):
        A = L + a1; B = A + n1; A2 = B + gg; B2 = A2 + n2
        q = sim40.run(l, A, B, A2=A2, B2=B2, L=int(L), maxf=int(L) + MAXF, **kw)
        for k, t, s in KEYS: out[k][i] = np.asarray(q[s]).reshape(sh[1:])
    return ax, out
def depth(M, st):
    if not M.any(): return 0.0
    M = np.pad(M, ((0, 0),)*4 + ((0, 1),))
    return float(distance_transform_edt(M, sampling=st).max())
def variant(l, what):
    q = copy.deepcopy(l)
    if what == 'sg_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'giant' and p.get('strong')]
    elif what == 'g_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'giant' and not p.get('strong')]
    elif what == 'gun_off': [t.update(item='ability_off') for t in q['turret']]
    elif what == 'geo_off': [g.update(item='ability_off') for g in q['geo']]
    elif what == 'geo_none': q['geo'] = []
    elif what == 'ms_off': [p.update(item='ability_off') for p in q['pulsar']]
    elif what == 'ms_none': q['pulsar'] = []
    elif what == 'no_comet': q['comet'] = []
    return q
def item_variants(l):  # 방치 검사 대상: 아이템 하나씩(무효·약화·제거)
    out = []
    for i, p in enumerate(l['planets']):
        for it in (('ability_off', 'gravity_down', 'gravity_off') if p.get('ab') else ('gravity_down', 'gravity_off')):
            q = copy.deepcopy(l); q['planets'][i]['item'] = it; out.append((f'p{i}:{it}', q))
    for k in ('turret', 'geo', 'pulsar'):
        for i in range(len(l[k])):
            q = copy.deepcopy(l); q[k][i]['item'] = 'ability_off'; out.append((f'{k}{i}:ability_off', q))
    for i in range(len(l['pulsar'])):
        for it in ('gravity_down', 'gravity_off'):
            q = copy.deepcopy(l); q['pulsar'][i]['item'] = it; out.append((f'pulsar{i}:{it}', q))
    return out
def idle_wins(l):
    Ls = np.arange(PER); q = sim40.run(l, Ls*0 + 99999, Ls*0 + 99999, L=0, maxf=MAXF + PER)  # 방치: L은 의미 없음? 아니면 아래
    n = 0
    for L in range(PER): n += int(sim40.run(l, [L], [L], L=int(L), maxf=int(L) + MAXF)['res'][0] == 1)
    return n
def goodmask(o, W): return W & (o['geo'] > 0)
def evals(l, st=None, full=True):
    st = st or tuple(int(x) for x in os.environ.get('ST', '12,6,3,10,3').split(','))
    ax, o = lattice(l, st); W = o['res'] == 1
    if W[:, :, 0, :, 0].any() or W.sum() < 30: return None
    good = goodmask(o, W) & ~W[:, :, :, :, :1] & ~W[:, :, :1]
    s = dict(W=int(W.sum()), G=int(good.sum()))
    if s['G'] == 0: return None
    s['Lw'] = round(float(good.any(axis=(1, 2, 3, 4)).mean()), 3)
    s['d'] = round(depth(good, st), 1)
    s['star'] = round(float((good & o['got']).sum()/max(good.sum(), 1)), 3)
    s['score'] = 0.0
    if not full or s['d'] < float(os.environ.get('DMIN', 5)): return s
    nd = 0.0
    for v in ('sg_off', 'g_off', 'gun_off', 'geo_off', 'ms_off', 'no_comet'):
        o2 = lattice(variant(l, v), st)[1]; W2 = o2['res'] == 1; g2 = goodmask(o2, W2)
        if v in ('sg_off', 'g_off', 'no_comet'):  # 위험물: 끄면 새 승리가 생겨야
            s[v] = round(float((g2 & ~good).sum()/good.sum()), 3); nd += min(1.0, s[v])
        else:  # 흐름을 바꾸는 것: 끄면 좋은 승리가 사라져야
            s[v] = round(float((W2 & good).sum()/good.sum()), 3); nd += min(1.0, 1.2 - s[v])
        if v == 'sg_off': s['sgLw'] = round(float(g2.any(axis=(1, 2, 3, 4)).mean()), 3); s['idle_sg'] = bool(W2[:, :, 0, :, 0].any())
    s['score'] = s['d']**2/25 * np.log1p(s['G']) * min(1.0, s['Lw']/0.13) * max(0.05, 1 - 5*max(0, s['Lw'] - 0.40)) \
        * (0.2 + nd) * min(1.0, 0.2 + s['sg_off']) * (0.0 if s['idle_sg'] else 1.0)
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def objs(l): return [np.array(p['p']) for p in l['planets']] + [np.array(t['p']) for t in l['turret']] + [np.array(p['p']) for p in l['pulsar']] + [np.array(g['p']) for g in l['geo']]
def far(l, p, dmin): return all(np.hypot(*(p - o_)) >= dmin for o_ in objs(l))
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def side(r): return 1 if r.random() < .5 else -1
def tr(l, A, N, A2=0, N2=0, maxf=MAXF):
    q = sim40.run(l, [A], [A + N], A2=[A2], B2=[A2 + N2], L=0, maxf=maxf, trace=True)
    return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
def jet_at(xy, k, off0, off1, cls, strong, r):  # 길 점 k를 가로지르는 기둥(방향 = 길 점 쪽 ± 25°)
    pj, d = perp_pt(xy, k, side(r)*U(r, off0, off1))
    to = xy[k] - pj; ang = np.degrees(np.arctan2(to[1], to[0])) + U(r, -15, 15)
    p = dict(p=(round(float(pj[0]), 1), round(float(pj[1]), 1)), cls=cls, ab='giant', dir=round(float(ang), 1), phase=round(U(r, 0, 4), 2))
    if strong: p['strong'] = True
    return p, pj
def comet_cross(xy, k, r, sp):  # 길 점 k를 가로지르는 혜성(4초 주기, 시작·끝 맵 밖 + 24)
    p_, d_ = perp_pt(xy, int(k), 0.0); u = np.array([-d_[1], d_[0]])*side(r)
    u = u*np.cos(np.radians(U(r, -30, 30))) + np.array([-u[1], u[0]])*np.sin(np.radians(U(r, -30, 30))); u /= np.hypot(*u)
    back = 4.0*sp*U(r, 0.3, 0.7); start = p_ - u*back
    return dict(p=(round(float(start[0]), 1), round(float(start[1]), 1)), v=(round(float(u[0]*sp), 1), round(float(u[1]*sp), 1)),
                phase=round(U(r, 0, 4), 3), period=4.0)
def gen(r):
    v = U(r, 130, 190); y0 = U(r, 200, H_ - 200); va = np.radians(U(r, -10, 10))
    l0 = dict(ship=(90.0, round(y0, 1)), v0=(round(v*np.cos(va), 2), round(v*np.sin(va), 2)), wb=(0, 0, W_, H_), fuel=round(U(r, 0.4, 0.65), 2),
              margin=160.0, vmax=float(os.environ.get('VMAX', 500)), planets=[], turret=[], pulsar=[], geo=[], comet=[])
    q, xy0 = tr(l0, 999, 0, maxf=400)
    ks0 = [k for k in range(len(xy0)) if 230 < xy0[k][0] < 380 and inside(xy0[k], 120)]
    if not ks0: F(0); return None
    tk = int(l0['fuel']*60)
    for _ in range(6):  # [1] 자이언트 + 밀기 1
        l = copy.deepcopy(l0); gj, pg = jet_at(xy0, ks0[r.integers(len(ks0))], 110, 165, 0, False, r); l['planets'].append(gj)
        A = r.integers(0, 110, 60); N = r.integers(int(tk*0.25), int(tk*0.7) + 1, 60)
        q = sim40.run(l, A, A + N, L=0, maxf=700, trace=True)
        TX = np.array([t[0] for t in q['tr']]); okk = [j for j in range(60) if q['res'][j] in (0, 4) and TX[:, j].max() > 900]
        if okk: break
    else: F(1); return None
    j = okk[r.integers(len(okk))]; A1, N1 = int(A[j]), int(N[j])
    q, xy = tr(l, A1, N1, maxf=900); n = len(xy) - 2
    ks = [k for k in range(A1 + N1, n) if 450 < xy[k][0] < 780 and inside(xy[k], 90)]
    if not ks: F(2); return None
    for _ in range(10):  # [2] 초거대 기둥
        kq = ks[r.integers(len(ks))]; sj, ps = jet_at(xy, kq, 170, 270, 1, True, r)
        if not inside(ps, 40) or not far(l, ps, 200): continue
        l2 = copy.deepcopy(l); l2['planets'].append(sj); q2, xy2 = tr(l2, A1, N1, maxf=900)
        if q2['res'][0] in (0, 4) and xy2[:, 0].max() > 900: l, xy = l2, xy2; break
    else: F(3); return None
    n = len(xy) - 2
    def put(xy, n, l, k0, k1, o0, o1, dmin, m=60):
        ks = [k for k in range(k0, min(n, k1)) if inside(xy[k], 70)]
        if not ks: return None, None
        for _ in range(15):
            k = ks[r.integers(len(ks))]; p, _d = perp_pt(xy, k, side(r)*U(r, o0, o1))
            if inside(p, m) and far(l, p, dmin): return k, p
        return None, None
    for _ in range(12):  # [2] 행성 L + 중력건
        kL, pL = put(xy, n, l, kq + 10, kq + 90, 205, 270, 200, 50)
        if pL is None: F('4a'); continue
        l2 = copy.deepcopy(l); l2['planets'].append(dict(p=(round(float(pL[0]), 1), round(float(pL[1]), 1)), cls=2))
        a_ = U(r, 0, 2*np.pi); pt_ = pL + np.array([np.cos(a_), np.sin(a_)])*U(r, 150, 210)
        if not (inside(pt_, 50) and far(l2, pt_, 130)): F('4b'); continue
        aim = np.degrees(np.arctan2(*(pL - pt_)[::-1])); reach = float(np.hypot(*(pL - pt_)))
        l2['turret'] = [dict(kind='gun', p=(round(float(pt_[0]), 1), round(float(pt_[1]), 1)), aim=round(float(aim), 2), reach=round(reach, 1),
                             period=240, phase=round(U(r, 0, 4), 2), target=2, up=True)]
        q2, xy2 = tr(l2, A1, N1, maxf=1100)
        if q2['res'][0] in (0, 1, 4) and len(xy2) > kL + 70 and float(np.hypot(*(xy2 - pt_).T).min()) > 50: l, xy = l2, xy2; break
        F(('4c', int(q2['res'][0]), len(xy2) > kL + 70))
    else: F(4); return None
    n = len(xy) - 2
    for _ in range(10):  # 밀리초 펄서 + 캐링턴
        kp, pp = put(xy, n, l, kL + 5, kL + 60, 90, 170, 170)
        if pp is None: continue
        l2 = copy.deepcopy(l); l2['pulsar'] = [dict(p=(round(float(pp[0]), 1), round(float(pp[1]), 1)), on=1.0, off=1.0, phase=round(U(r, 0, 2), 2), strong=True)]
        q2, xy2 = tr(l2, A1, N1, maxf=MAXF); n2 = len(xy2) - 2
        kc, pc = put(xy2, n2, l2, kp + 10, kp + 80, 0, 40, 150)
        if pc is None: continue
        l2['geo'] = [dict(p=(round(float(pc[0]), 1), round(float(pc[1]), 1)), r=round(U(r, 70, 95), 1), flip=2.0, phase=round(U(r, 0, 2), 2), strong=True)]
        N2 = max(4, tk - N1); A2 = int(kc - U(r, 5, 40))
        q2, xy2 = tr(l2, A1, N1, A2, N2, maxf=MAXF)
        if q2['res'][0] in (0, 1, 4) and q2['geo_f'][0] > 0 and len(xy2) > kc + 50: l, xy = l2, xy2; break
    else: F(5); return None
    n = len(xy) - 2
    qb, xb = tr(l, A1, N1, maxf=MAXF)
    def dB(p): return float(np.hypot(*(xb - p).T).min())
    kg_ = [g for g in range(kc + 20, min(n, kc + 220)) if inside(xy[g], 70) and far(l, xy[g], 110) and dB(xy[g]) > 80]
    if not kg_: F(11); return None
    P = []
    for k_ in range(4):
        for dd in (-6, -3, 3, 6):
            v_ = [A1, N1, A2 - A1 - N1, N2]; v_[k_] += dd; P.append(v_)
    P = np.maximum(np.array(P), 0); Aa = P[:, 0]; Bb = Aa + P[:, 1]; A2a = Bb + P[:, 2]; B2a = A2a + P[:, 3]
    qp = sim40.run(l, Aa, Bb, A2=A2a, B2=B2a, L=0, maxf=MAXF, trace=True)
    TX = np.array([t[0] for t in qp['tr']]); TY = np.array([t[1] for t in qp['tr']])
    cnt = [int((np.hypot(TX - xy[g][0], TY - xy[g][1]).min(axis=0) < 30).sum()) for g in kg_]
    best_ = int(np.max(cnt))
    if best_ < int(os.environ.get('PMIN', 9)): F(12); return None
    gs = [g for g, c in zip(kg_, cnt) if c == best_]; kG = gs[r.integers(len(gs))]
    G = xy[kG]; l['G'] = (round(float(G[0]), 1), round(float(G[1]), 1))
    for _ in range(2):  # 혜성 둘: Goal 앞 길을 가로지름
        kk = int(r.integers(max(kc, kG - 90), max(kc + 1, kG - 15)))
        l['comet'].append(comet_cross(xy, kk, r, U(r, 40, 70)))
    ax, o = lattice(l, (24, 12, 6, 20, 6)); W = o['res'] == 1
    if W[:, :, 0, :, 0].any() or goodmask(o, W).sum() < 3: F(13); return None
    for v in ('g_off', 'sg_off'):  # 두 기둥이 이기는 칸을 실제로 가름
        W2 = lattice(variant(l, v), (24, 12, 6, 20, 6))[1]['res'] == 1
        if (W2 & ~W).sum() < 0.15*W.sum(): F(14 if v == 'g_off' else 15); return None
    return l

if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, ev=0)
    while time.time() - t0 < secs:
        st['tries'] += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; s = evals(l)
        if not s: print('none', flush=True); continue
        st['ev'] += 1; print({k: s[k] for k in s if k != 'score'}, round(s['score'], 2), flush=True)
        if s['score'] > 0 or s['d'] >= 4:
            best.append((s, l)); best.sort(key=lambda o: -(o[0]['score'] + o[0]['d']*0.01)); json.dump(best[:15], open(f't147b_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
