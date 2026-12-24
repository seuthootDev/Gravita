# T156b Stage 142 본 맵 생성기(강화 테서랙트): 연사 포대 줄 × 반복 FRB 파면 → 밀기 →
#  [본 맵 1] 붉은 주황 블랙홀(연료 tf) / [본 맵 2] ◆ 태양풍 띠(답, 강화 wind, 본 맵 2만)가 청색 거성 코로나 위로 들어 올림 → 행성 L → 혜성 흐름 → Goal.
# planets = [반복 FRB 행성, 행성 L(cls 2)]. turret = [연사(strong laser 240), 극저온탄(strong freeze 240)]. sun = [청색 거성]. W_ = 답 바람 띠. cs = 혜성 흐름.
# mode 0 = 답 없음, 1 = 본 맵 1(블랙홀, 연료 tf), 2 = 답. S = [L, a1, N1, 0, 0] (밀기 하나).
# python t156b_g.py gen|opt <seed> <secs> [in.json ...] → t156b_p_<seed>.json   env: LAA(연사 각) · CRH(극저온 맞는 비율 하한) · TOP
import sys, json, time, math, copy, os, numpy as np, t156b_fast as F
W, H = 1600, 756; MF = 900; FAIL = {}; PER = F.PER; V_ = np.array; M = F.M; LA, CR = 0, 1; FR, PL = 0, 1
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=60): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def tk(l, mode=2): return int(round((l['tf'] if mode == 1 else l['fuel'])*60))
def comets(c):  # 혜성 흐름 → 혜성 셋(12초 주기, 4초 간격, 시작·끝 맵 밖) — t152a 식
    a = math.radians(c['tilt']); d = V_([math.sin(a), math.cos(a)])*c['up']; Lh = (H/2 + 172)/math.cos(a); T = 12.0; v = d*2*Lh/T; p = V_([c['x'], H/2]) - d*Lh
    return [dict(p=tuple(np.round(p, 2).tolist()), v=tuple(np.round(v, 3).tolist()), phase=round(c['ph'] + 4*k, 3), period=T, **({'item': c['item']} if c.get('item') else {})) for k in range(3)]
def full(l, mode=2):
    l = dict(l); O = l.pop('O_', None); l.pop('S1', None); tf = l.pop('tf', None); wa = l.pop('W_', None); c = l.pop('cs', None); nb = l.pop('neb', None)
    if nb: l['clouds'] = [dict(nb, strong=True)]
    l['wind'] = [wa] if (mode == 2 and wa) else []
    if c: l['comet'] = comets(c)
    if mode == 1 and O is not None: l['tess'] = dict(hole=[tuple(O)], room=None, points=[]); l['fuel'] = tf
    return l
def go(l, X, mode=2, maxf=MF, **kw): return F.run(full(l, mode), *X, maxf=maxf, **kw)
def xy(l, S, mode=2, maxf=MF): q = go(l, [[s] for s in S], mode, maxf, trace=True); return q, V_([(a[0][0], a[1][0], a[2][0], a[3][0]) for a in q['tr']])
def side(T, k, off): h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*V_([-math.sin(h), math.cos(h)]), math.degrees(h)
def alive(q, upto=None): return q['res'][0] in (0, 1, 17) or (upto is not None and q['fr'][0] > upto)
def sweepL(l, S, mode=2, step=4, maxf=MF):
    Ls = np.arange(0, PER, step); return go(l, [Ls] + [np.full(len(Ls), s) for s in S[1:]], mode, maxf)
def wb_in(T, c, sz, ang):
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); rx = T[:, 0] - c[0]; ry = T[:, 1] - c[1]
    return np.where((abs(rx*ca + ry*sa) < sz[0]/2) & (abs(-rx*sa + ry*ca) < sz[1]/2))[0]
def st0(r):
    U = r.uniform
    l = dict(ship=rd((U(80, 130), U(200, 560))), v0=rd(U(170, 250)*u(U(-25, 25))), wb=(0, 0, W, H), fuel=round(U(.45, .8), 2), margin=160., vmax=float(round(U(380, 560))),
             planets=[], turret=[], sun=[], refl=[], storm=[]); l['tf'] = round(min(1.3, l['fuel'] + U(.15, .4)), 2)
    return l, [0, int(U(0, 30)), int(U(.5, .85)*tk(l)), 0, 0]
def st_la(r, l, S):  # 연사 포대: 출발 직선을 얕게 가로지름(판단 ① 문)
    q, T = xy(l, S, 0); ks = [k for k in range(15, min(len(T) - 2, 70)) if inb(T[k], 110)]
    if not ks: return no('la0')
    k = int(r.choice(ks)); h = math.degrees(math.atan2(T[k, 3], T[k, 2])); LAA = [float(x) for x in os.environ.get('LAA', '15,40').split(',')]; a_ = h + r.choice([-1, 1])*r.uniform(*LAA); d = r.uniform(150, 260); p = T[k, :2] + d*u(a_)
    if not inb(p, 30) or dist(p, l['ship']) < 100: return no('la1')
    la = dict(kind='laser', p=rd(p), aim=round(math.degrees(math.atan2(T[k, 1] - p[1], T[k, 0] - p[0])), 2), reach=round(d + r.uniform(50, 140), 1), period=240, phase=0.0, strong=True)
    l['turret'].append(la)
    for ph in r.permutation(np.arange(0, 240, 6)):
        la['phase'] = round(ph/60, 4); q = sweepL(l, S, 0, 4, 200); hit = (q['res'] == 15).mean()
        if .25 <= hit <= .55 and q['res'][0] != 15: return True
    l['turret'].pop(); return no('la2')
def st_fr(r, l, S):  # 반복 FRB 행성: 출발 길 곁 — 파면이 L에 따라 길을 바꿈
    q, T = xy(l, S, 0); ks = [k for k in range(20, min(len(T) - 2, 110)) if inb(T[k], 120)]
    if not ks: return no('fr0')
    for _ in range(6):
        k = int(r.choice(ks)); cls = int(r.integers(0, 2)); R, gr = M.PLANET[cls][:2]; p, _ = side(T, k, r.choice([-1, 1])*r.uniform(R + 50, gr - 40))
        if not inb(p, R + 30) or dist(p, l['ship']) < 180 or dist(p, l['turret'][LA]['p']) < R + 50: no('fr1'); continue
        l['planets'] = [dict(p=rd(p), cls=cls, ab='frb', strong=True, phase=round(r.uniform(0, 3), 2))]
        q2 = sweepL(l, S, 0, 4, S[1] + S[2] + 120); hit = (q2['frb_n'] > 0).mean()
        if not (.25 <= hit <= .9): no('fr2'); continue
        if not alive(dict(res=q2['res'][:1], fr=q2['fr'][:1]), S[1] + S[2] + 100): no('fr3'); continue
        return True
    l['planets'] = []; return no('fr4')
def st_wb(r, l, S):  # 답 태양풍 띠(본 맵 2만): 밀기 끝 곁, 옆으로 들어 올림
    U = r.uniform; q, T = xy(l, S, 0); e = S[1] + S[2]; ks = [k for k in range(max(10, e - 10), min(len(T) - 2, e + 60)) if inb(T[k], 110)]
    if not ks: return no('wb0')
    k = int(r.choice(ks)); h = math.degrees(math.atan2(T[k, 3], T[k, 2])); sz = (int(U(150, 240)), int(U(90, 150))); ang = (h + r.choice([-1, 1])*U(55, 115)) % 360
    ang = ang - 360 if ang > 180 else ang; cc = T[k, :2] + U(-20, 20)*u(h) + U(-15, 15)*u(h + 90)
    if dist(cc, l['ship']) < 200 or dist(cc, l['planets'][FR]['p']) < 120: return no('wb1')
    l['W_'] = dict(p=rd(cc), size=list(sz), ang=round(ang, 2), acc=120.0, strong=True); q2, T2 = xy(l, S)
    ii = wb_in(T2, cc, sz, ang)
    if len(ii) < 8: l.pop('W_'); return no('wb2')
    if not alive(q2, k + 120): l.pop('W_'); return no('wb3')
    j = min(k + 110, len(T) - 1, len(T2) - 1)
    if np.hypot(*(T[j, :2] - T2[j, :2])) < 30: l.pop('W_'); return no('wb4')
    return int(ii[-1])
def st_gi(r, l, S, kw):  # 청색 거성: 띠 뒤 길 곁 — 답 없음(mode 0)·원본 띠면 잡힘
    U = r.uniform; q, T = xy(l, S); ks = [k for k in range(kw + 10, min(len(T) - 2, kw + 150)) if inb(T[k], 100)]
    if not ks: return no('gi0')
    for _ in range(8):
        k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*U(*[float(x) for x in os.environ.get('GD', '230,420').split(',')]))
        if not (130 < p[0] < W - 130 and 130 < p[1] < H - 130) or dist(p, l['ship']) < 300 or dist(p, l['W_']['p']) < 200 or dist(p, l['planets'][FR]['p']) < 260: no('gi1'); continue
        l['sun'] = [dict(p=rd(p), strong=True, phase=round(U(0, 4), 2))]; q2, T2 = xy(l, S)
        if not alive(q2, k + 140): no('gi2'); continue
        if alive(xy(l, S, 0)[0], k + 200): no('gi3'); continue
        if alive(xy(worig(l), S)[0], k + 200): no('gi4'); continue
        u2 = k + 220; s2 = surv(l, S, 2, u2)
        if s2 < .08 or surv(l, S, 0, u2) > .25*s2 or surv(worig(l), S, 2, u2) > .25*s2: no('gi6'); continue
        return k
    l['sun'] = []; return no('gi5')
def st_O(r, l, S):  # 본 맵 1: 밀기를 다른 길이로(연료 tf) 블랙홀에, 방치 길은 안 닿게
    t1 = tk(l, 1); S1 = [S[0], max(0, S[1] + int(r.uniform(-15, 25))), int(r.uniform(.4, 1)*t1), 0, 0]; q1, T1 = xy(dict(l, fuel=l['tf']), S1, 0)
    if not alive(q1, S1[1] + S1[2] + 60): return no('O0')
    ks = [j for j in range(S1[1] + S1[2] + 15, min(len(T1) - 2, S1[1] + S1[2] + 220)) if inb(T1[j], 100)]
    if not ks: return no('O1')
    T0 = xy(dict(l, fuel=l['tf']), [S[0], 0, 0, 0, 0], 0)[1]; T2 = xy(l, S)[1]
    for j in r.permutation(ks)[:12]:
        if np.hypot(*(T0[:, :2] - T1[j, :2]).T).min() < 220 or np.hypot(*(T2[:, :2] - T1[j, :2]).T).min() < 120: no('Oi'); continue
        if l['sun'] and dist(T1[j], l['sun'][0]['p']) < 260: no('Os'); continue
        l['O_'] = rd(T1[j, :2])
        if go(l, [[s] for s in S1], 1)['res'][0] == 17 and idle(l, 1, 6) == 0: l['S1'] = S1; return True
    l.pop('O_', None); return no('O2')
def st_cr(r, l, S):  # 극저온탄: 본 맵 2 출발 길을 가로지름(판단 ④ 문), 본 맵 1 해법은 안 맞게
    q, T = xy(l, S); ks = [k for k in range(10, min(len(T) - 2, S[1] + 20)) if inb(T[k], 100)]
    if not ks: return no('cr0')
    for _ in range(4):
        k = int(r.choice(ks)); h = math.degrees(math.atan2(T[k, 3], T[k, 2])); a_ = h + r.choice([-1, 1])*r.uniform(*[float(x) for x in os.environ.get('CRA', '20,140').split(',')]); d = r.uniform(150, 260); p = T[k, :2] + d*u(a_)
        if not inb(p, 30) or dist(p, l['ship']) < 100 or dist(p, l['turret'][LA]['p']) < 90 or dist(p, l['planets'][FR]['p']) < 110: no('cr1'); continue
        cr = dict(kind='freeze', p=rd(p), aim=round(a_ + 180, 2), reach=round(d + r.uniform(30, 90), 1), period=240, phase=0.0, strong=True); l['turret'].append(cr)
        for ph in r.permutation(np.arange(0, 240, 6)):
            cr['phase'] = round(ph/60, 4); q2 = sweepL(l, S, 2, 4); hit = (q2['frz_n'] > 0).mean()
            iS = S[0]//4
            if not (float(os.environ.get('CRH', .08)) <= hit <= .65): no('crh'); continue
            if q2['frz_n'][iS] > 0 or not alive(dict(res=q2['res'][iS:iS + 1], fr=q2['fr'][iS:iS + 1]), S[1] + S[2] + 250): no('crs'); continue
            if go(l, [[s] for s in l['S1']], 1)['res'][0] != 17: no('cro'); continue
            return True
        l['turret'].pop(); no('cr2')
    return no('cr3')
def st_pl(r, l, S, kg):  # 행성 L: 거성 뒤 길 곁, 길을 Goal 쪽으로 꺾음
    q, T = xy(l, S); ks = [k for k in range(kg + 20, min(len(T) - 2, kg + 160)) if inb(T[k], 130)]
    if not ks: return no('pl0')
    for _ in range(8):
        k = int(r.choice(ks)); R = M.PLANET[2][0]; p, _ = side(T, k, r.choice([-1, 1])*r.uniform(R + 50, R + 150))
        if not inb(p, R + 30) or dist(p, l['sun'][0]['p']) < 260 or dist(p, l['W_']['p']) < 130 or dist(p, l['O_']) < 200 or min(dist(p, t['p']) for t in l['turret']) < R + 50: no('pl1'); continue
        l['planets'].append(dict(p=rd(p), cls=2)); q2, T2 = xy(l, S)
        if not alive(q2, k + 100) or go(l, [[s] for s in l['S1']], 1)['res'][0] != 17: l['planets'].pop(); no('pl2'); continue
        j = min(k + 100, len(T) - 1, len(T2) - 1)
        if np.hypot(*(T[j, :2] - T2[j, :2])) < 50: l['planets'].pop(); no('pl3'); continue
        return k
    return no('pl4')
def st_cs(r, l, S, kp):  # 혜성 흐름: 행성 L 뒤 길을 세로로 가로지름(240f 간격)
    q, T = xy(l, S); e = len(T) if q['res'][0] == 0 else int(q['fr'][0]); ks = [k for k in range(kp + 10, min(e - 2, kp + 120)) if inb(T[k], 100) and T[k, 0] > 900]
    if not ks: return no('cs0')
    for _ in range(6):
        k = int(r.choice(ks)); c = dict(x=round(float(T[k, 0] + r.uniform(-30, 30)), 1), tilt=round(r.uniform(-25, 25), 1), up=int(r.choice([-1, 1])), ph=0.0); l['cs'] = c; best = None
        for ph in r.permutation(np.arange(0, 12, .1))[:40]:
            c['ph'] = round(float(ph), 2); q2 = sweepL(l, S, 2, 4); hit = (q2['res'] == 18).mean()
            if q2['res'][S[0]//4] in (18, 6): continue
            if go(l, [[s] for s in l['S1']], 1)['res'][0] != 17: continue
            if .1 <= hit <= .6: best = c['ph']; break
        if best is not None: return k
        l.pop('cs'); no('cs1')
    return no('cs2')
def surv(l, S, mode, upto):  # 넓은 입력(L 8f × 밀기 시작 3 × 길이 3)이 upto 프레임까지 살아 있는 비율
    Ls = np.arange(0, PER, 8); a = np.maximum(0, S[1] + V_([-15, 0, 15])); t = tk(l, mode); n = np.unique(np.clip(V_([S[2]//2, S[2], (S[2] + t)//2]), 1, t))
    X = [x.ravel() for x in np.meshgrid(Ls, a, n, indexing='ij')]; q = go(l, X + [X[0]*0, X[0]*0], mode, upto)
    return float(np.isin(q['res'], (0, 1, 17)).mean())
def neb_xy(nb, f):  # 엔진 DarkNebula 자리(sim36 식): p + travel × 삼각파
    tv = nb.get('travel', (0.0, 0.0)); Lt = math.hypot(*tv)
    if Lt < 1e-6: return V_(nb['p'], float)
    s_ = ((f/60.0 + nb.get('phase', 0.0))*M.NEBULA_SPEED) % (2*Lt); k_ = (s_ if s_ <= Lt else 2*Lt - s_)/Lt; return V_(nb['p'], float) + V_(tv)*k_
def neb_in(l, X, w, ns=300):  # 이긴 입력 중 밀기 시작 자리가 성운(반경 r × 1.6) 안인 비율
    nb = l.get('neb')
    if not nb or len(w) == 0: return 0.
    w = w[np.random.default_rng(3).permutation(len(w))[:ns]]; qq = go(l, [x[w] for x in X], 2, trace=True); R = nb['r']*M.NEBULA_SCALE; k = 0
    for i in range(len(w)):
        a1 = int(X[1][w[i]]); p = (qq['tr'][a1][0][i], qq['tr'][a1][1][i]); k += math.dist(p, neb_xy(nb, int(X[0][w[i]]) + a1)) < R
    return k/len(w)
def neb_init(l, S):  # 이긴 입력 밀기 시작 무리 가운데에 성운(왕복 40px)
    Ls, a, n, R2 = grid(l, 2); X = fl_((Ls, a, n, a*0, a*0)); w = np.where(R2.ravel() == 1)[0]; w = w[np.random.default_rng(3).permutation(len(w))[:300]]; qq = go(l, [x[w] for x in X], 2, trace=True)
    P = V_([(qq['tr'][int(X[1][i])][0][j], qq['tr'][int(X[1][i])][1][j]) for j, i in enumerate(w)]); A1 = X[1][w]; c = np.median(P[A1 <= np.percentile(A1, float(os.environ.get('NEBQ', 100)))], 0); h = np.random.default_rng(4).uniform(0, 180)
    l['neb'] = dict(p=rd(c), r=60, travel=rd(40*u(h)), phase=0.0); return l
def worig(l): l = copy.deepcopy(l); l['W_'] = dict(l['W_']); l['W_'].pop('strong'); return l
def bad_modes(l): return [(l, 0), (l, 1), (worig(l), 2)]
def st_G(r, l, S, kd):  # Goal: 흔든 입력이 모이고 나쁜 모드는 안 오는 자리
    q, T = xy(l, S); e = len(T) if q['res'][0] == 0 else int(q['fr'][0]); js = [j for j in range(kd + 10, min(e - 2, kd + 220), 3) if inb(T[j], 60) and T[j, 0] > 900]
    if not js: return no('G0')
    d_ = np.arange(-12, 13, 4); P = V_([(S[0] + a, S[1] + b, S[2] + c, 0, 0) for a in d_ for b in d_ for c in (-4, -2, 0, 2, 4)]).T; P[0] %= PER; P[1:] = np.maximum(P[1:], 0); P[2] = np.maximum(P[2], 1)
    def mind(l_, P, mode):
        qq = go(l_, list(P), mode, trace=True); x = V_([t_[0] for t_ in qq['tr']]); y = V_([t_[1] for t_ in qq['tr']]); fr = np.arange(len(x))[:, None]; x = np.where(fr < np.where(qq['res'] > 0, qq['fr'], 9999)[None], x, 1e9)
        return V_([(np.hypot(x - T[j, 0], y - T[j, 1]).min(0) < 26).mean() for j in js])
    g0 = mind(l, P, 2); bad = np.max([mind(l_, P, m) for l_, m in bad_modes(l)], 0); v = g0 - 3*bad; j = int(np.argmax(v))
    if g0[j] < .05 or bad[j] > .05: return no('Gw')
    l['G'] = rd(T[js[j], :2])
    if go(l, [[s] for s in S])['res'][0] != 1: l.pop('G'); return no('G1')
    return True
def gen(r):
    l, S = st0(r)
    if not st_la(r, l, S) or not st_fr(r, l, S): return None
    kw = st_wb(r, l, S)
    if kw is None: return None
    kg = st_gi(r, l, S, kw)
    if kg is None or not st_O(r, l, S) or not st_cr(r, l, S): return None
    kp = st_pl(r, l, S, kg)
    if kp is None: return None
    kc = st_cs(r, l, S, kp)
    if kc is None: return None
    if not st_G(r, l, S, kc): return None
    return l, S
def idle(l, mode=2, step=4): return int(np.isin(go(l, (np.arange(0, PER, step), 0, 0, 0, 0), mode, 1300)['res'], (1, 17)).sum())
def fl_(X): return [np.repeat(X[0], len(X[1]))] + [np.tile(x, len(X[0])) for x in X[1:]]
def grid(l, mode=2, Ls=None, A=np.arange(0, 151, 5), st=3):
    Ls = np.arange(0, PER, 4) if Ls is None else Ls; a, n = [x.ravel() for x in np.meshgrid(A, np.arange(2, tk(l, mode) + 1, st), indexing='ij')]
    return Ls, a, n, go(l, fl_((Ls, a, n, a*0, a*0)), mode)['res'].reshape(len(Ls), -1)
def orig(l, k): l = copy.deepcopy(l); l[k[0]][k[1]].pop('strong', None); return l
BD = np.arange(-9, 10); KI = [x.ravel() for x in np.meshgrid(range(3), range(19), indexing='ij')]
def bands(l, S, mode=2, code=1):  # L·a1·N1 띠(한 밀기)
    k, i = KI; P = np.tile(V_(S, int), (len(k), 1)); P[np.arange(len(k)), k] += BD[i]; bad = (P[:, 1:3] < 0).any(1) | (P[:, 2] < 1); P[:, 1:] = np.maximum(P[:, 1:], 0); P[:, 0] %= PER
    q = go(l, list(P.T), mode); out = []
    for h in ((q['res'] == code) & ~bad).reshape(3, 19):
        a = b = 9
        while h[9] and a > 0 and h[a-1]: a -= 1
        while h[9] and b < 18 and h[b+1]: b += 1
        out.append(int(b-a+1) if h[9] else 0)
    return out
def score(l, cur=0.):
    Ls, a, n, R2 = grid(l, 2); w = R2 == 1; m = int(w.sum())
    if m < 10: return dict(s=m*1e-6, n=m)
    Lw = float(w.any(1).mean()); o = dict(n=m, Lw=round(Lw, 3))
    R0 = grid(l, 0)[3]; R1 = grid(l, 1)[3]; g0 = int((R0 == 1).sum()); g1 = int((R1 == 1).sum()); c1 = R1 == 17; Lc = float(c1.any(1).mean()); i2 = idle(l, 2); i1 = idle(l, 1)
    gw = int((grid(worig(l), 2)[3] == 1).sum()); o.update(g0=g0, g1=g1, gw=gw, Lc=round(Lc, 3), i2=i2, i1=i1)
    E = math.exp; s = E(-8*max(0, .15 - Lw)/.15)*E(-20*max(0, Lw - .22))*min(1, m/200)**.3/(1 + g0/3)/(1 + g1/3)/(1 + gw/3)*E(-25*max(0, .12 - Lc))*E(-10*max(0, Lc - .35))/(1 + i2)/(1 + i1)
    if s < cur: return dict(o, s=0)
    ch = {}
    m1 = max(1, int(c1.sum()))
    for nm, l2, md in (('la', orig(l, ('turret', LA)), 1), ('cr', orig(l, ('turret', CR)), 2), ('fr', orig(l, ('planets', FR)), 2), ('gi', orig(l, ('sun', 0)), 2)):
        if md == 1: w2 = grid(l2, 1)[3] == 17; lost = float((c1 & ~w2).sum()/m1); new = float((w2 & ~c1).sum()/m1)  # 연사 = 본 맵 1 판단 ①: 코어 칸으로 잼
        else: w2 = grid(l2, 2)[3] == 1; lost = float((w & ~w2).sum()/m); new = float((w2 & ~w).sum()/m)
        ch[nm] = (round(lost, 2), round(new, 2)); s *= .3 + .7*min(1, (lost + new)/.3)
    lr = copy.deepcopy(l); lr['turret'][LA]['item'] = 'ability_off'; lr['turret'][LA].pop('strong'); lr['turret'][LA]['reach'] = 1.0  # 연사 사실상 없앰(사거리 1)
    c0 = grid(lr, 1)[3] == 17; ch['la0'] = round(float((c0 & ~c1).sum()/m1), 2); s *= .2 + .8*min(1, ch['la0']/.4)  # 연사가 막는 코어 칸(판단 ①)
    o['ch'] = ch
    if l.get('neb'):
        X = fl_((Ls, a, n, a*0, a*0)); fin = neb_in(l, X, np.where(w.ravel())[0]); o['neb'] = round(fin, 2); s *= math.exp(-6*max(0, .8 - fin))
        wa = l['W_']; gap = dist(l['neb']['p'], wa['p']) - l['neb']['r']*M.NEBULA_SCALE - .5*max(wa['size']) - 10; o['ngap'] = round(gap); s *= math.exp(-3*max(0, -gap)/100)
        sg = dist(l['neb']['p'], l['ship']) - l['neb']['r']*M.NEBULA_SCALE - math.hypot(*l['neb']['travel']) - 20; o['sgap'] = round(sg); s *= math.exp(-3*max(0, -sg)/100)  # 출발 우주선을 가리지 않게
    if s < cur: return dict(o, s=0)
    i, j = np.where(w); V = np.stack([Ls[i], a[j], n[j], 0*i, 0*i], 1); V = V[np.random.default_rng(5).permutation(len(V))[:25]]
    bb = max((min(min(b), 10), -v[2], b, v.tolist()) for v in V for b in [bands(l, v.tolist())])[2:]; bb = (min(bb[0]),) + tuple(bb); o['band'] = bb[1]; o['sol'] = [int(x) for x in bb[2]]; o['fuel'] = round(bb[2][2]/tk(l), 2)
    s *= (.1 + .9*min(1, max(0, (bb[0] - 2)/6))**1.5)*math.exp(-10*max(0, o['fuel'] - .88)); o['s'] = s; return o
def ok(l):
    T = [t['p'] for t in l['turret']]; G = l.get('G'); P = [p['p'] for p in l['planets']]; sp = l['sun'][0]['p']
    return all(inb(t, 25) for t in T) and all(dist(T[i], T[j]) > 70 for i in range(len(T)) for j in range(i)) and all(dist(t, l['ship']) > 90 for t in T) \
        and inb(l['O_'], 90) and all(inb(p, 70) and dist(p, l['O_']) > 200 for p in P) and 130 < sp[0] < W - 130 and 130 < sp[1] < H - 130 and dist(sp, l['O_']) > 250 \
        and .3 <= l['fuel'] <= .95 and l['fuel'] < l['tf'] <= 1.3 and 300 <= l['vmax'] <= 620 and (G is None or (inb(G, 55) and all(dist(G, t) > 60 for t in T) and dist(G, l['O_']) > 120))
def mut(l, r, sc):
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 15 if l.get('neb') else 13))
        if k < 2:
            q = l['turret'][k]; q['phase'] = round((q['phase'] + N(0, .08*sc)) % (q['period']/60), 4)
            if r.random() < .4: q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2))
            if r.random() < .4: q['aim'] = round(q['aim'] + N(0, 2*sc), 2); q['reach'] = round(float(q['reach'] + N(0, 6*sc)), 1)
        elif k == 2: q = l['planets'][FR]; q['phase'] = round((q['phase'] + N(0, .1*sc)) % 3, 2); q['p'] = rd(V_(q['p']) + N(0, 6*sc, 2))
        elif k == 3: q = l['planets'][PL]; q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2))
        elif k == 4: q = l['W_']; q['p'] = rd(V_(q['p']) + N(0, 6*sc, 2)); q['ang'] = round(q['ang'] + N(0, 4*sc), 2)
        elif k == 5: l['O_'] = rd(V_(l['O_']) + N(0, 12*sc, 2))
        elif k == 6: l['vmax'] = float(round(l['vmax'] + N(0, 10*sc))); l['fuel'] = round(float(l['fuel'] + N(0, .03*sc)), 2); l['tf'] = round(float(l['tf'] + N(0, .04*sc)), 2)
        elif k == 7: l['v0'] = rd(V_(l['v0']) + N(0, 4*sc, 2))
        elif k in (8, 9): l['G'] = rd(V_(l['G']) + N(0, 12*sc, 2))
        elif k == 10: q = l['sun'][0]; q['p'] = rd(V_(q['p']) + N(0, 6*sc, 2)); q['phase'] = round((q['phase'] + N(0, .1*sc)) % 4, 2)
        elif k == 11: c = l['cs']; c['ph'] = round((c['ph'] + N(0, .1*sc)) % 12, 2); c['x'] = round(c['x'] + N(0, 8*sc), 1)
        elif k >= 13: q = l['neb']; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2)); q['r'] = int(np.clip(q['r'] + N(0, 3*sc), 45, 80))
        else: q = l['W_']; q['size'] = [int(np.clip(q['size'][0] + N(0, 6*sc), 120, 260)), int(np.clip(q['size'][1] + N(0, 5*sc), 80, 170))]
    return l
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); K = int(os.environ.get('TOP', 6)); ng = it = 0
    KEYS = ('neb', 'ngap', 'sgap', 'n', 'Lw', 'g0', 'g1', 'gw', 'Lc', 'i2', 'i1', 'ch', 'band', 'fuel')
    if md == 'gen':
        C = []
        while time.time() - t0 < secs:
            ng += 1; x = gen(r)
            if not x: continue
            l, S = x; o = score(l); C.append((o, l, o.get('sol', S))); print(len(C), round(o['s'], 4), {k_: o.get(k_) for k_ in KEYS}, flush=True)
        C.sort(key=lambda o: -o[0]['s']); pool = C[:K]; print('gen', ng, 'built', len(C), FAIL, round(time.time()-t0))
    else:
        pool = sorted([(score(l), l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))[:K] for l in [neb_init(l, S) if os.environ.get('NEB') and not l.get('neb') else l]], key=lambda o: -o[0]['s'])[:K]; print([round(o[0]['s'], 4) for o in pool], round(time.time()-t0), flush=True)
        while time.time() - t0 < secs:
            i = int(r.integers(len(pool))); o, l, S = pool[i]; l2 = mut(l, r, r.choice([.3, 1, 2])); it += 1
            if not ok(l2): continue
            o2 = score(l2, o['s'])
            if o2['s'] > o['s']: pool[i] = (o2, l2, o2.get('sol', S)); print(it, round(o2['s'], 4), {k_: o2.get(k_) for k_ in KEYS}, flush=True)
        pool.sort(key=lambda o: -o[0]['s']); print('it', it)
    json.dump(pool, open(f't156b_p_{seed}.json', 'w'))
