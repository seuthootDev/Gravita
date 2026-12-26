# T158d Stage 149 본 맵 생성기(이중 테서랙트 강화 2, 세 층 같은 지도·같은 출발). 지도 env W149·H149(기본 1600x900), MF149(기본 900).
#  [층 1] 극저온탄 x 강화 설치탄(바람) 박자 출발(밀기 없음) -> 행성 M 곁 -> 붉은 블랙홀 A   (틀린 L = 얼어 늦음·바람에 밀려 초대질량·맵 밖)
#  [층 2] + ● 가속 반사판(방 A 답) -> 출발 L + 밀기 -> 초대질량 원반 틈 -> 블랙홀 B        (다음 바퀴)
#  [층 3] + ● + ▲ 태양풍 띠(방 B 답) -> 불안정 웜홀 출구 박자 -> 청색 거성 코로나 위 -> TGF 비켜 -> Goal (다음 바퀴)
# planets = [행성 M(cls 1)], turret = [극저온탄(freeze strong, per 240), 강화 설치탄(deploy wind strong, per 360 = 240 켜짐 + 120 꺼짐)], smbh = [초대질량].
# 키: HA·HB 블랙홀 · EA(● dict(refl=[..])) · EB(▲ dict(wind=[..])) · L3(층 3 요소 dict — 모든 층에 더함) · G · fu [층 1, 2, 3] 탱크(초).
# python t158d_g.py <seed> <secs> -> t158d_l1_<seed>.json (층 1 통과본)   env: SV0 SM0 SM1 HLO HHI
import sys, json, time, math, copy, os, numpy as np, t158d_fast as F
W, H = int(os.environ.get('W149', 1600)), int(os.environ.get('H149', 900)); MF = int(os.environ.get('MF149', 900)); FAIL = {}; PER = F.PER; V_ = np.array; M = F.M
HLO, HHI = float(os.environ.get('HLO', .15)), float(os.environ.get('HHI', .22)); DIR = os.path.dirname(os.path.abspath(__file__))
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return V_([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=50): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1; return None
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def full(l, mode=3, elA='ans', elB='ans', off=()):
    """mode 1·2·3 = 층. elA/elB = 'ans' | None | 틀린 요소 dict. off = 능력 무효로 볼 (키, 번호) 목록(관여 검사)."""
    l = copy.deepcopy(l); ha = l.pop('HA', None); hb = l.pop('HB', None); ea = l.pop('EA', None); eb = l.pop('EB', None); l3 = l.pop('L3', None)
    fu = l.pop('fu', [0., .6, 0.]); g = l.pop('G', None)
    for k in ('_i', 'S'): l.pop(k, None)
    def add(el):
        for k, v in (el or {}).items(): l[k] = list(l.get(k, [])) + copy.deepcopy(list(v))
    add(l3)  # 층 3 요소(웜홀·청색 거성·TGF)와 Goal은 세 층 같은 지도라 모든 층에 있음(셋째 바퀴, 148과 같음)
    if g: l['G'] = g
    if mode >= 2: add(ea if elA == 'ans' else elA)
    if mode == 3: add(eb if elB == 'ans' else elB)
    if mode == 1 and ha: l['tess'] = dict(hole=[tuple(ha)], room=None, points=[])
    if mode == 2 and hb: l['tess'] = dict(hole=[tuple(hb)], room=None, points=[])
    for k, i in off: l[k][i] = dict(l[k][i], item='ability_off')
    l['fuel'] = fu[mode-1]
    return l
TGT = {1: 17, 2: 17, 3: 1}
def go(l, X, mode=3, maxf=MF, elA='ans', elB='ans', off=(), **kw): return F.run(full(l, mode, elA, elB, off), *X, maxf=maxf, **kw)
def trc(q, e=0): return V_([(a[0][e], a[1][e], a[2][e], a[3][e]) for a in q['tr']])
def xy(l, s, mode=1, **kw): q = go(l, [[v] for v in s], mode, trace=True, **kw); return q, trc(q)
def side(T, k, off): h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*V_([-math.sin(h), math.cos(h)]), math.degrees(h)
def tk(l, m): return int(round(l['fu'][m-1]*60))
LS = np.arange(0, PER, 4); L1 = np.arange(0, PER)  # 거친 L(4f) · 고운 L(1f, 창·띠)
def sweep(l, m=1, maxf=MF, Ls=LS, trace=False, **kw): return go(l, [Ls, 0, 0], m, maxf, trace=trace, **kw)
def alive_to(q, f): return (q['res'] == 0) | (q['fr'] > f)
def paths(q):  # 프레임 x 궤적 X, Y (죽은 뒤 NaN)
    tr = q['tr']; X = V_([a[0] for a in tr]); Y = V_([a[1] for a in tr]); end = np.where(q['res'] > 0, q['fr'], len(tr))
    fr = np.arange(len(tr))[:, None]; return np.where(fr < end[None], X, np.nan), np.where(fr < end[None], Y, np.nan)
def st0(r):
    U = r.uniform
    return dict(ship=rd((U(80, 170), U(220, 680))), v0=rd(U(170, 250)*u(U(-14, 14))), wb=(0, 0, W, H), margin=140., vmax=float(round(U(380, 460))),
                planets=[], turret=[], smbh=[], fu=[0.0, round(U(.4, .7), 2), 0.0])
def st_planet(r, l):  # 행성 M: 방치 길 곁(휘게) — 길이 M에 휘어 지도 안쪽으로
    q, T = xy(l, [0, 0, 0]); e = len(T) if q['res'][0] == 0 else int(q['fr'][0])
    ks = [k for k in range(110, min(e, 320)) if inb(T[k], 170)]
    if not ks: return no('p0')
    R, gr = M.PLANET[1][:2]
    for _ in range(8):
        k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*r.uniform(R + 60, gr - 20))
        if not inb(p, R + 110) or dist(p, l['ship']) < 380: no('p1'); continue
        l['planets'] = [dict(p=rd(p), cls=1)]; return True
    return no('p2')
def st_turrets(r, l):  # 극저온 빔이 출발 직후 길을 가로지름(맞으면 45f 멈춤 + 서리 감속) · 설치탄 바람 띠가 그 뒤 길 위에서 켜졌다 꺼짐
    for _ in range(14):
        l['turret'] = []; q, T = xy(l, [0, 0, 0]); e = len(T) if q['res'][0] == 0 else int(q['fr'][0])
        ks = [k for k in range(30, min(e, 100)) if inb(T[k], 90)]
        if not ks: return no('t0')
        k = int(r.choice(ks)); c, h = side(T, k, 0.); th = r.uniform(6, 15); a = h + 180 + r.choice([-1, 1])*th; D = r.uniform(60, 90)/math.sin(math.radians(th))
        tp = V_(T[k, :2]) - D*u(a)  # 맞바로 쏨(길 앞쪽에서 얕게, 맞는 L 20~50%: 수직이면 3~5%)
        if not inb(tp, 30) or dist(tp, l['planets'][0]['p']) < 140 or np.hypot(*(T[:e, :2] - tp).T).min() < 50: no('t1'); continue
        fz = dict(kind='freeze', p=rd(tp), aim=round(a, 2), reach=round(D + r.uniform(40, 100), 1), period=240, phase=round(float(r.uniform(0, 4)), 3), strong=True)
        ks2 = [k2 for k2 in range(k + 40, min(e, k + 200)) if inb(T[k2], 120)]
        if not ks2: no('t2'); continue
        k2 = int(r.choice(ks2)); c2 = V_(T[k2, :2]); _, h2 = side(T, k2, 0.); bp = c2 + r.uniform(170, 280)*u(h2 + r.choice([-1, 1])*r.uniform(60, 120))
        sz = (round(float(r.uniform(200, 280))), round(float(r.uniform(80, 120)))); ang = round(h2 + r.choice([-1, 1])*r.uniform(45, 100), 1)
        if not inb(bp, 30) or dist(bp, tp) < 150 or dist(bp, l['planets'][0]['p']) < 140 or dist(bp, c2) < math.hypot(*sz)/2 + 30 + 20: no('t3'); continue
        if dist(tp, c2) < math.hypot(*sz)/2 + 50: no('t3b'); continue  # C23: 띠 윤곽 ↔ 포대 몸체 > 30px
        dp = dict(kind='deploy', p=rd(bp), aim=round(math.degrees(math.atan2(c2[1] - bp[1], c2[0] - bp[0])), 2), reach=round(dist(bp, c2), 1), period=360,
                  phase=round(float(r.uniform(0, 6)), 3), strong=True, dep=dict(kind='wind', ang=ang, size=sz))
        l['turret'] = [fz, dp]; l['_i'] = dict(kf=int(k), kw=int(k2))
        try: s = sweep(l)
        except AssertionError: no('t4'); continue
        fr = (s['frz_n'] > 0).mean() if 'frz_n' in s else .5
        sv = np.isin(s['res'], (0, 4)).mean()
        if not (.2 < fr < .8): no('t5'); continue
        if sv < float(os.environ.get('SV0', .3)): no('t6'); continue
        return True
    l['turret'] = []; return None
def st_smbh(r, l):  # 초대질량: 층 1 살아남은 길에서 SM0~SM1 떨어진 칸(층 2 ●가 그쪽으로 튕김) — 넣은 뒤에도 살아남음 >= SV0
    q = sweep(l, trace=True); X, Y = paths(q)
    best = []
    for x in range(240, W - 239, 80):  # 원반(180)이 맵 안에 다 보이게 가장자리 240
        for y in range(240, H - 239, 80):
            d = float(np.nanmin(np.hypot(X - x, Y - y)))
            if float(os.environ.get('SM0', 400)) <= d <= float(os.environ.get('SM1', 560)) and dist((x, y), l['ship']) > 500 and dist((x, y), l['planets'][0]['p']) > 330 and all(dist((x, y), s_['p']) > float(os.environ.get('SMG', 650)) for s_ in l.get('sun', [])): best.append((x, y))
    if not best: return no('s0')
    for i in r.permutation(len(best))[:6]:
        l['smbh'] = [dict(p=(float(best[i][0]), float(best[i][1])), phase=round(float(r.uniform(0, 180)), 1))]
        sv = np.isin(sweep(l)['res'], (0, 4)).mean()
        if sv >= float(os.environ.get('SV0', .3)): return True
        no('s1')
    l['smbh'] = []; return None
def st_giant(r, l):  # 셋째 바퀴: 청색 거성(영향권 476)은 1600x900에서 층 1·2 길을 늘 건드려 바탕에 넣음(env GIANT=1) — 살아남은 길에서 GR0~GR1, 넣은 뒤 살아남음 >= SV0
    q = sweep(l, trace=True); X, Y = paths(q); best = []
    for x in range(160, W - 159, 60):
        for y in range(160, H - 159, 60):
            d = float(np.nanmin(np.hypot(X - x, Y - y)))
            if float(os.environ.get('GR0', 300)) <= d <= float(os.environ.get('GR1', 460)) and dist((x, y), l['ship']) > 450 and dist((x, y), l['planets'][0]['p']) > 350 and min([dist((x, y), t_['p']) for t_ in l['turret']] + [1e9]) > 200: best.append((x, y))
    if not best: return no('g0')
    for i in r.permutation(len(best))[:6]:
        l['sun'] = [dict(p=(float(best[i][0]), float(best[i][1])), strong=True, phase=round(float(r.uniform(0, 4)), 2))]
        if np.isin(sweep(l)['res'], (0, 4)).mean() >= float(os.environ.get('SV0', .3)): return True
        no('g1')
    l.pop('sun', None); return None
def window(w): return float(np.asarray(w).mean())
def wd(w): return 0 if HLO <= w <= HHI else min(abs(w - HLO), abs(w - HHI))
def bands(w):  # 이긴 L 묶음 길이(1f 격자, 고리) — 짧은 것부터
    w = list(np.asarray(w, bool)); n = len(w)
    if all(w): return [n]
    s = w.index(False); w = w[s:] + w[:s]; runs = []; k = 0
    for v in w + [False]:
        if v: k += 1
        elif k: runs.append(k); k = 0
    return sorted(runs)
def st_holeA(r, l):  # 블랙홀 A: 살아남은 길 위 점 -> 고운 창(1f) HLO~HHI, 가장 짧은 띠 >= 6f
    q = sweep(l, trace=True); X, Y = paths(q); ok = np.nonzero(alive_to(q, 160))[0]
    if len(ok) < 5: return no('a0')
    cand = []
    for _ in range(int(os.environ.get('NHA', 60))):
        i = int(r.choice(ok)); col = X[:, i]; e = int(np.sum(~np.isnan(col))) - 2
        if e < 150: continue
        f = int(r.integers(int(os.environ.get('HAF0', 120)), e)) if e > int(os.environ.get('HAF0', 120)) else 120; p = (X[f, i], Y[f, i])
        if inb(p, 70) and dist(p, l['ship']) > 350 and dist(p, l['planets'][0]['p']) > M.PLANET[1][0] + 80 and dist(p, l['smbh'][0]['p']) > 300: cand.append(p)
    best = None
    for p in cand:
        l2 = dict(l, HA=rd(p)); w = sweep(l2)['res'] == 17; s = window(w); d = wd(s)
        if os.environ.get('DBGA'): print('ha w', round(s, 3), flush=True)
        if d > .03: continue
        wf = sweep(l2, Ls=L1)['res'] == 17; s = window(wf); bb = bands(wf); d = wd(s) + (0 if bb and bb[0] >= 6 else .05)
        if best is None or d < best[0]: best = (d, l2, s, bb)
        if d == 0: break
    if best is None: return no('a1')
    if best[0] > 0: return no('aw')
    return best[1], best[2], best[3]
def inv1(l, wf=None):  # 층 1 관여: 극저온·설치를 원본(능력 무효)으로 -> 이긴 L이 바뀐 비율
    wf = (sweep(l, Ls=L1)['res'] == 17) if wf is None else wf; n0 = max(1, int(wf.sum())); out = {}
    for name, key in (('freeze', ('turret', 0)), ('deploy', ('turret', 1))):
        w2 = sweep(l, Ls=L1, off=(key,))['res'] == 17; out[name] = round(float((wf ^ w2).sum())/n0, 2)
    return out
def gen(seed, secs):
    r = np.random.default_rng(seed); t0 = time.time(); out = []; st = dict(base=0, tu=0, sm=0, ha=0)
    while time.time() - t0 < secs:
        l = st0(r)
        if not st_planet(r, l): continue
        st['base'] += 1
        if os.environ.get('GIANT') == '2' and not st_giant(r, l): continue  # 거성 먼저(포대가 휜 길 위에)
        if not st_turrets(r, l): continue
        st['tu'] += 1
        if os.environ.get('GIANT') == '1' and not st_giant(r, l): continue
        if not st_smbh(r, l): continue
        st['sm'] += 1
        res = st_holeA(r, l)
        if not res: continue
        l, w, bb = res; st['ha'] += 1; wf = sweep(l, Ls=L1)['res'] == 17
        iv = inv1(l, wf)
        if min(iv.values()) < .3: no('inv'); continue
        win_L = [int(x) for x in np.nonzero(wf)[0] if x < 360]
        if not win_L: no('L360'); continue
        l['_i'] = dict(l.get('_i', {}), w1=round(w, 3), band1=bb[:3], inv1=iv, n1=int(wf.sum()), L1=win_L[len(win_L)//2]); out.append(l)
        print('ok', len(out), l['_i'], flush=True)
        json.dump(out, open(os.path.join(DIR, f't158d_l1_{seed}.json'), 'w'), indent=0)
    print('stages', st)
    return out

# ---- 층 2: ● 가속 반사판 + 밀기 판 -> 초대질량 원반 곁 -> 블랙홀 B (python t158d_g.py l2 <l1 json> <seed> <secs> -> t158d_l2_<seed>.json) ----
NA2 = int(os.environ.get('NA2', 36)); HB0, HB1 = [float(x) for x in os.environ.get('HBR', '70,160').split(',')];  # 블랙홀 B = 원반 고리(180) 안쪽 -> 틈을 지나야 닿음
L2C = np.arange(0, PER, 8)
def grid2(l, sL=4, sA=6, sN=3, nA=NA2, **kw):  # 층 2 격자 L x A x N -> 블랙홀 B bool
    t = tk(l, 2); Ls = np.arange(0, PER, sL); As = np.arange(0, nA*sA, sA); Ns = np.arange(3, t + 1, sN)
    LL, AA, NN = [x.ravel() for x in np.meshgrid(Ls, As, Ns, indexing='ij')]
    return (go(l, [LL, AA, NN], 2, **kw)['res'] == 17).reshape(len(Ls), len(As), len(Ns))
def bundle(r, l, n=2000):
    t = tk(l, 2); return [r.integers(0, PER, n), r.integers(0, NA2*6, n), r.integers(3, t + 1, n)]
def dens(X, Y, c=40):
    GX, GY = W//c + 1, H//c + 1; n = X.shape[1]; S = np.zeros((n, GX, GY), bool)
    for f in range(0, X.shape[0], 3):
        ok = ~np.isnan(X[f]) & (X[f] > 0) & (X[f] < W) & (Y[f] > 0) & (Y[f] < H); i = np.nonzero(ok)[0]
        S[i, (X[f, i]//c).astype(int), (Y[f, i]//c).astype(int)] = True
    return S
def dil(D, k):
    for _ in range(k): E_ = D.copy(); E_[1:] += D[:-1]; E_[:-1] += D[1:]; E_[:, 1:] += D[:, :-1]; E_[:, :-1] += D[:, 1:]; D = E_
    return D
def st_l2(r, l):  # ● 자리: 밀기 다발 한 길 위, 튕긴 방향 = 초대질량 중심에서 옆으로 SMB_OFF 비낀 곳 -> 블랙홀 B = ● 있는 다발만 가는 칸
    sm = V_(l['smbh'][0]['p']); X = bundle(r, l); q0 = go(l, X, 2, 700, elA=None, trace=True); X0, Y0 = paths(q0)
    sv = np.nonzero(alive_to(q0, 140))[0]
    if len(sv) < 20: return no('r0')
    D0 = dil(dens(X0, Y0).mean(0), int(os.environ.get('HDIL2', 2)))
    for _ in range(int(os.environ.get('NR', 16))):
        i = int(r.choice(sv)); col = X0[:, i]; e = int(np.sum(~np.isnan(col))) - 2
        if e < 100: no('r1'); continue
        f = int(r.integers(50, min(e, 320))); p = V_([X0[f, i], Y0[f, i]]); d_in = V_([X0[f, i] - X0[f-2, i], Y0[f, i] - Y0[f-2, i]]); d_in /= np.hypot(*d_in) + 1e-9
        if not inb(p, 90) or dist(p, sm) < 380 or dist(p, l['planets'][0]['p']) < 120 or min(dist(p, t_['p']) for t_ in l['turret']) < 90: no('r2'); continue
        to = sm - p; to /= np.hypot(*to); nrm_ = V_([-to[1], to[0]]); tgt = sm + r.choice([-1, 1])*r.uniform(*[float(x) for x in os.environ.get('SMO', '220,340').split(',')])*nrm_
        d_out = tgt - p; d_out /= np.hypot(*d_out); nv = d_out - d_in
        if np.hypot(*nv) < .6: no('r3'); continue  # 거의 안 꺾음 -> 반사판 아님
        sa = math.atan2(nv[0], -nv[1])  # 판 방향 = 법선의 수직
        ea = dict(refl=[dict(p=rd(p), ang=round(sa, 4), len=float(round(r.uniform(110, 150))), boost=True)])
        l2 = dict(copy.deepcopy(l), EA=ea); q = go(l2, X, 2, 700, trace=True); X1, Y1 = paths(q)
        S1 = dens(X1, Y1); D1 = S1.mean(0); Sc = D1 - 3*D0
        cand = [(Sc[a, b], ((a + .5)*40, (b + .5)*40)) for a in range(Sc.shape[0]) for b in range(Sc.shape[1]) if Sc[a, b] > 0 and inb(((a + .5)*40, (b + .5)*40), 70)]
        cand = [x for x in cand if dist(x[1], l['ship']) > 350 and dist(x[1], l['HA']) > 250 and HB0 <= dist(x[1], sm) <= HB1 and dist(x[1], l['planets'][0]['p']) > M.PLANET[1][0] + 80]
        if not cand: no('r4'); continue
        cand.sort(key=lambda x: -x[0]); best = None
        for _, hb in cand[:int(os.environ.get('NHB', 10))]:
            l3 = dict(copy.deepcopy(l2), HB=rd(hb))
            G = grid2(l3, sL=8, sA=8, sN=4)
            w = float(G.any(axis=(1, 2)).mean())
            if os.environ.get('DBG'): print('w2c', round(w, 3), flush=True)
            if wd(w) > .05: no('r5'); continue
            if grid2(l3, sL=8, sA=8, sN=4, elA=None).any(): no('rn'); continue  # ● 없이 문 B 0
            if (sweep(l3, 2, 1400, Ls=L1)['res'] == 17).any(): no('ri'); continue  # 방치 0
            G = grid2(l3); w = float(G.any(axis=(1, 2)).mean()); d = wd(w)
            if best is None or d < best[0]: best = (d, l3, w, G)
            if d == 0: break
        if best and best[0] == 0: return best[1], best[2], best[3]
        no('rw')
    return None
def smbh_inv(l, G):  # 이긴 칸 가운데 초대질량 중심 200 안(원반 고리 안쪽)을 지난 몫 · 초대질량 무효면 이긴 칸 바뀜
    idx = np.argwhere(G); t = tk(l, 2)
    if len(idx) == 0: return 0., 0.
    sel = idx[np.random.default_rng(0).permutation(len(idx))[:300]]; X = [sel[:, 0]*4, sel[:, 1]*6, 3 + sel[:, 2]*3]
    q = go(l, X, 2, trace=True); XX, YY = paths(q); sm = l['smbh'][0]['p']; inn = float((np.nanmin(np.hypot(XX - sm[0], YY - sm[1]), 0) < 200).mean())
    G2 = grid2(l, off=(('smbh', 0),)); ch = float((G ^ G2).sum())/max(1, int(G.sum())); return round(inn, 2), round(ch, 2)
def gen2(src, seed, secs):
    r = np.random.default_rng(seed); t0 = time.time(); out = []; Ls1 = json.load(open(src)); k = 0
    while time.time() - t0 < secs:
        l = copy.deepcopy(Ls1[k % len(Ls1)]); k += 1; l['fu'][1] = round(float(r.uniform(.4, .7)), 2)
        res = st_l2(r, l)
        if not res: continue
        l, w2, G = res; inn, ch = smbh_inv(l, G)
        l['_i'] = dict(l['_i'], src=(k - 1) % len(Ls1), w2=round(w2, 3), n2=int(G.sum()), disc_in=inn, smbh_inv=ch); out.append(l)
        print('L2', len(out), l['_i'], flush=True)
        json.dump(out, open(os.path.join(DIR, f't158d_l2_{seed}.json'), 'w'), indent=0)
    return out
if __name__ == '__main__' and sys.argv[1] == 'l2':
    out = gen2(sys.argv[2], int(sys.argv[3]), float(sys.argv[4])); print('found', len(out), 'FAIL', dict(sorted(FAIL.items(), key=lambda x: -x[1])))
elif __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); out = gen(seed, secs)
    json.dump(out, open(os.path.join(DIR, f't158d_l1_{seed}.json'), 'w'), indent=0)
    print('seed', seed, 'found', len(out), 'FAIL', dict(sorted(FAIL.items(), key=lambda x: -x[1])))
