# T147c Stage 123 퍼즐 생성기(t147b_g 틀): 설치탄 폭풍(출발 길 위, 360f 중 240f 설치 = 출발 창) · 행성 S → 밀기 1 → 강화 TGF(넓은 영역, 잠김 120f)
#  → 원본 TGF 곁 → 반사판(튕김) → 밀기 2 → 태양풍 띠 → 초대질량 원반 틈 → 고리 안 Goal(초대질량이 세서 고리를 건너면 틈으로 빨려 들거나 원반에 닿음).
#  밀기 1 [L+A1, L+A1+N1), 밀기 2 [L+A1+N1+G, +N2). PER 720(TGF 240f, 원반 360f, 설치탄 360f 켜짐 240f).
#  강화 TGF는 길이 몸체 + 90~135 띠(원본 영역 밖, 강화 영역 안)를 지나게 놓음.
# python t147c_g.py <seed> <secs> → t147c_g_<seed>.json  (sim40, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, numpy as np, sim40
from scipy.ndimage import distance_transform_edt
W_, H_ = 1600, 756
PER = 720
MAXF = int(os.environ.get("MAXF", 1300))
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def nmax(l): return int(np.ceil(l['fuel']*60)) + 2
KEYS = (('res', np.int8, 'res'), ('used', np.float32, 'used'), ('wind', np.int16, 'wind_f'), ('lock', np.int16, 'lock_f'),
        ('bnc', np.int16, 'bounce_f'), ('got', bool, 'got'))
def axes(l, st):
    sL, sA, sN, sG, sM = st
    return (np.arange(0, PER, sL), np.arange(int(os.environ.get('AMIN0', 40)), int(os.environ.get('AMAX', 160)), sA), np.arange(0, nmax(l) + 1, sN),
            np.arange(0, int(os.environ.get('GMAX', 200)), sG), np.arange(0, nmax(l) + 1, sM))
def lattice(l, st=(24, 8, 3, 10, 3), Ls=None, **kw):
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
    if what == 'stgf_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'tgf' and p.get('strong')]
    elif what == 'tgf_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'tgf' and not p.get('strong')]
    elif what == 'dep_off': [t.update(item='ability_off') for t in q['turret']]
    elif what == 'sw_off': [w.update(item='ability_off') for w in q['wind']]
    elif what == 'no_wind': q['wind'] = []
    elif what == 'sm_plain': [h.update(item='ability_off') for h in q['smbh']]
    elif what == 'no_refl': q['refl'] = []
    return q
def item_variants(l):  # 방치 검사 대상: 아이템 하나씩(무효·약화·제거)
    out = []
    for i, p in enumerate(l['planets']):
        for it in (('ability_off', 'gravity_down', 'gravity_off') if p.get('ab') else ('gravity_down', 'gravity_off')):
            q = copy.deepcopy(l); q['planets'][i]['item'] = it; out.append((f'p{i}:{it}', q))
    for i in range(len(l['smbh'])):
        for it in ('ability_off', 'gravity_down', 'gravity_off'):
            q = copy.deepcopy(l); q['smbh'][i]['item'] = it; out.append((f'smbh{i}:{it}', q))
    for k in ('turret', 'wind'):
        for i in range(len(l[k])):
            q = copy.deepcopy(l); q[k][i]['item'] = 'ability_off'; out.append((f'{k}{i}:ability_off', q))
    return out
def goodmask(o, W): return W & (o['wind'] > 0)
def evals(l, st=None, full=True):
    st = st or tuple(int(x) for x in os.environ.get('ST', '24,8,3,10,3').split(','))
    ax, o = lattice(l, st); W = o['res'] == 1
    if W[:, :, 0, :, 0].any() or W.sum() < 30: return None
    good = goodmask(o, W) & ~W[:, :, :, :, :1] & ~W[:, :, :1]
    s = dict(W=int(W.sum()), G=int(good.sum()))
    if s['G'] == 0: return None
    s['Lw'] = round(float(good.any(axis=(1, 2, 3, 4)).mean()), 3)
    s['d'] = round(depth(good, st), 1)
    s['star'] = round(float((good & o['got']).sum()/max(good.sum(), 1)), 3)
    s['lock'] = round(float((good & (o['lock'] > 0)).sum()/good.sum()), 3)
    s['one'] = round(float(W[:, :, -2:, :, 0].any(axis=(1, 2, 3)).mean()), 3)  # 탱크 전부 밀기 1만으로 이기는 L 비율
    s['score'] = 0.0
    if not full or s['d'] < float(os.environ.get('DMIN', 5)): return s
    nd = 0.0
    for v in ('stgf_off', 'tgf_off', 'sm_plain', 'dep_off', 'sw_off', 'no_refl'):
        o2 = lattice(variant(l, v), st)[1]; W2 = o2['res'] == 1; g2 = goodmask(o2, W2)
        if v in ('stgf_off', 'tgf_off', 'sm_plain', 'dep_off'):  # 위험물: 끄면 새 승리가 생겨야
            s[v] = round(float((g2 & ~good).sum()/good.sum()), 3); nd += min(1.0, s[v])
        else:  # 흐름을 바꾸는 것: 끄면 좋은 승리가 사라져야
            s[v] = round(float((W2 & good).sum()/good.sum()), 3); nd += min(1.0, 1.2 - s[v])
        if v == 'stgf_off': s['idle_st'] = bool(W2[:, :, 0, :, 0].any())
    s['score'] = s['d']**2/25 * np.log1p(s['G']) * min(1.0, s['Lw']/0.13) * max(0.05, 1 - 5*max(0, s['Lw'] - 0.40)) \
        * (0.2 + nd) * min(1.0, 0.1 + s['stgf_off']/0.3) * (0.0 if s['idle_st'] else 1.0) * max(0.1, 1 - 3*s['one'])
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def objs(l): return ([np.array(p['p']) for p in l['planets']] + [np.array(t['p']) for t in l['turret']] + [np.array(w['p']) for w in l['wind']]
                     + [np.array(r_['p']) for r_ in l['refl']])
def far(l, p, dmin): return all(np.hypot(*(p - o_)) >= dmin for o_ in objs(l)) and all(np.hypot(*(p - np.array(h['p']))) >= 200 + dmin*0.3 for h in l['smbh'])
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def side(r): return 1 if r.random() < .5 else -1
def tr(l, A, N, A2=0, N2=0, maxf=MAXF):
    q = sim40.run(l, [A], [A + N], A2=[A2], B2=[A2 + N2], L=0, maxf=maxf, trace=True)
    return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
def rp(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def gen(r):
    v = U(r, 130, 190); y0 = U(r, 200, H_ - 200); va = np.radians(U(r, -10, 10))
    l0 = dict(ship=(90.0, round(y0, 1)), v0=(round(v*np.cos(va), 2), round(v*np.sin(va), 2)), wb=(0, 0, W_, H_), fuel=round(U(r, 0.4, 0.65), 2),
              margin=160.0, vmax=float(os.environ.get('VMAX', 500)), planets=[], turret=[], wind=[], smbh=[], refl=[])
    q, xy0 = tr(l0, 999, 0, maxf=400)
    tk = int(l0['fuel']*60)
    # [1] 설치탄 폭풍(출발 길 위) + 행성 S
    ks0 = [k for k in range(30, 70) if k < len(xy0) and inside(xy0[k], 120)]
    if not ks0: F(0); return None
    for _ in range(8):
        l = copy.deepcopy(l0); k1 = ks0[r.integers(len(ks0))]; c1, _d = perp_pt(xy0, k1, U(r, -12, 12))
        rch = U(r, 140, 200); ga = U(r, 0, 2*np.pi); pT = c1 - np.array([np.cos(ga), np.sin(ga)])*rch
        if not (inside(pT, 40) and min(np.hypot(*(xy0 - pT).T)) >= 80): continue
        l['turret'] = [dict(kind='deploy', p=rp(pT), aim=round(float(np.degrees(ga)), 2), reach=round(rch, 1), period=360,
                            phase=round(U(r, 0, 6), 2), dep=dict(kind='storm', r=round(U(r, 36, 46), 1)), item='ability_off')]  # 생성 중엔 폭풍 없음, 끝에서 켬
        ks = [k for k in range(k1 + 15, k1 + 70) if k < len(xy0) and inside(xy0[k], 100)]
        if not ks: continue
        pS, _d = perp_pt(xy0, ks[r.integers(len(ks))], side(r)*U(r, 110, 170))
        if not (inside(pS, 60) and far(l, pS, 120) and np.hypot(*(pS - c1)) > 150): continue
        l['planets'].append(dict(p=rp(pS), cls=0))
        q, xy = tr(l, 999, 0, maxf=500)
        if q['res'][0] in (0, 4) and len(xy) > 200: break
    else: F(1); return None
    # [2] 강화 TGF M: 밀기 없는 길 옆(길이 몸체 + 90~135 띠 = 강화 영역에만 듦), 그 안에서 밀기 1
    ks = [k for k in range(95, 170) if k < len(xy) - 2 and inside(xy[k], 90)]
    if not ks: F(2); return None
    for _ in range(10):
        k2 = ks[r.integers(len(ks))]; pG, _d = perp_pt(xy, k2, side(r)*U(r, 148, 182))
        if not (inside(pG, 60) and far(l, pG, 200)): continue
        l2 = copy.deepcopy(l); l2['planets'].append(dict(p=rp(pG), cls=1, ab='tgf', phase=round(U(r, 0, 4), 3), strong=True))
        A = r.integers(max(0, k2 - 50), k2 + 10, 60); N = r.integers(int(tk*0.25), int(tk*0.7) + 1, 60)
        q = sim40.run(l2, A, A + N, L=0, maxf=800, trace=True)
        TX = np.array([t[0] for t in q['tr']]); okk = [j for j in range(60) if q['res'][j] in (0, 4) and TX[:, j].max() > 850]
        if okk: l = l2; break
    else: F(3); return None
    j = okk[r.integers(len(okk))]; A1, N1 = int(A[j]), int(N[j])
    q, xy = tr(l, A1, N1, maxf=900); n = len(xy) - 2
    def put(xy, n, l, k0, k1, o0, o1, dmin, m=60):
        ks = [k for k in range(k0, min(n, k1)) if inside(xy[k], 70)]
        if not ks: return None, None
        for _ in range(15):
            k = ks[r.integers(len(ks))]; p, _d = perp_pt(xy, k, side(r)*U(r, o0, o1))
            if inside(p, m) and far(l, p, dmin): return k, p
        return None, None
    # [2] 원본 TGF S
    for _ in range(10):
        k3, p3 = put(xy, n, l, k2 + 25, k2 + 90, 75, 125, 190)
        if p3 is None: continue
        l2 = copy.deepcopy(l); l2['planets'].append(dict(p=rp(p3), cls=0, ab='tgf', phase=round(U(r, 0, 4), 3)))
        q2, xy2 = tr(l2, A1, N1, maxf=MAXF)
        if q2['res'][0] in (0, 4) and len(xy2) > k3 + 60: l, xy = l2, xy2; break
    else: F(4); return None
    n = len(xy) - 2
    # [3] 반사판: 원본 TGF 뒤 길 위(튕긴 뒤 방향이 바뀜 → 밀기 2는 밀기 1로 대신 못 함)
    for _ in range(12):
        ks = [k for k in range(k3 + 10, min(n, k3 + 90)) if inside(xy[k], 110)]
        if not ks: break
        k6 = ks[r.integers(len(ks))]; d6 = xy[k6 + 1] - xy[k6 - 1]; a6 = np.arctan2(d6[1], d6[0]) + side(r)*np.radians(U(r, 35, 80))
        c6 = xy[k6]
        if not far(l, c6, 140): continue
        l2 = copy.deepcopy(l); l2['refl'] = [dict(p=rp(c6), ang=round(float(a6 % np.pi), 3), len=round(U(r, 140, 210), 1))]
        q2, xy2 = tr(l2, A1, N1, maxf=MAXF)
        if q2['res'][0] in (0, 4) and q2['bounce_f'][0] > 0 and len(xy2) > k6 + 60: l, xy = l2, xy2; break
    else: F(6); return None
    if not l['refl']: F(6); return None
    n = len(xy) - 2; kb = int(q2['bounce_f'][0])
    # [3] 밀기 2(튕긴 뒤) + 태양풍 띠
    for _ in range(10):
        N2 = max(4, tk - N1); A2 = int(max(A1 + N1 + 6, kb + U(r, 4, 30)))
        q2, xy2 = tr(l, A1, N1, A2, N2, maxf=MAXF)
        if not (q2['res'][0] in (0, 4) and len(xy2) > A2 + N2 + 60): continue
        ks = [k for k in range(A2 + N2 + 5, min(len(xy2) - 2, A2 + N2 + 70)) if inside(xy2[k], 110)]
        if not ks: continue
        k4 = ks[r.integers(len(ks))]; dd = xy2[k4 + 1] - xy2[k4 - 1]; c4 = xy2[k4]
        if not far(l, c4, 150): continue
        l2 = copy.deepcopy(l)
        l2['wind'] = [dict(p=rp(c4), size=(round(U(r, 170, 250), 1), round(U(r, 70, 100), 1)),
                           ang=round(float(np.degrees(np.arctan2(dd[1], dd[0])) + side(r)*U(r, 25, 80)), 2), strong=True)]
        q3, xy3 = tr(l2, A1, N1, A2, N2, maxf=MAXF)
        if q3['res'][0] in (0, 4) and q3['wind_f'][0] > 0 and len(xy3) > k4 + 50: l, xy = l2, xy3; break
    else: F(5); return None
    if not l['wind']: F(5); return None
    n = len(xy) - 2; k6 = k4
    # [3] 초대질량: 길이 고리(180) 안으로 드는 자리, 위상 = 틈으로 듦(결과 5 = 틈 지나 빨려 듦) → Goal = 고리 안 길 점
    for _ in range(12):
        k5, p5 = put(xy, n, l, k6 + 15, k6 + 90, 40, 150, 140, 190)
        if p5 is None: continue
        okp = []
        for ph in range(0, 360, 20):
            l2 = copy.deepcopy(l); l2['smbh'] = [dict(p=rp(p5), phase=float(ph))]
            q2, xy2 = tr(l2, A1, N1, A2, N2, maxf=MAXF)
            if q2['res'][0] == 5:
                dd = np.hypot(*(xy2 - p5).T); kin = [g for g in range(len(xy2)) if 50 < dd[g] < 160 and inside(xy2[g], 60)]
                if kin: okp.append((l2, xy2, kin))
        if okp: l, xy, kin = okp[r.integers(len(okp))]; break
    else: F(7); return None
    qb, xb = tr(l, A1, N1, maxf=MAXF)
    def dB(p): return float(np.hypot(*(xb - p).T).min())
    kg_ = [g for g in kin if all(np.hypot(*(xy[g] - o_)) >= 110 for o_ in objs(l)) and dB(xy[g]) > 35]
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
    if best_ < int(os.environ.get('PMIN', 6)): F(12); return None
    gs = [g for g, c in zip(kg_, cnt) if c == best_]; kG = gs[r.integers(len(gs))]
    l['G'] = rp(xy[kG])
    l['turret'][0].pop('item')
    ax, o = lattice(l, (48, 12, 6, 20, 6)); W = o['res'] == 1
    Lw = goodmask(o, W).any(axis=(1, 2, 3, 4)).mean()
    if not 0.08 <= Lw <= 0.5: F(15); return None
    if W[:, :, 0, :, 0].any() or goodmask(o, W).sum() < 3: F(13); return None
    W2 = lattice(variant(l, 'stgf_off'), (48, 12, 6, 20, 6))[1]['res'] == 1  # 강화 TGF가 이기는 칸을 실제로 가름
    if (W2 & ~W).sum() < 0.15*W.sum(): F(14); return None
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
            best.append((s, l)); best.sort(key=lambda o: -(o[0]['score'] + o[0]['d']*0.01)); json.dump(best[:15], open(f't147c_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
