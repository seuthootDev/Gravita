# T158c Stage 148 본 맵 생성기(이중 테서랙트 강화 1 + 일반 1 직렬, 세 층 같은 지도·같은 출발). 지도 env W148·H148(기본 1600x900), MF148(기본 900).
#  [층 1] 연사 x 확산 봉인탄 박자 출발 -> 밀기(봉인탄 잠김이면 못 밂) -> 붉은 블랙홀 A
#  [층 2] + ● 허리케인(방 A 답, 행성 M 둘레 공전) -> 출발 박자로 고리에 드는 때 -> 감겨 주황 블랙홀 B   (밀기 없음)
#  [층 3] + ● + ◆ 웜홀(방 B 답) -> 출구(봉인탄 원 너머) -> 링 안 밀기 -> TGF·거대 플레어 박자 비켜 -> Goal
# planets = [행성 M(cls 1), 거대 플레어 마그네타(strong), (층 3) 강화 TGF], turret = [연사(laser strong), 확산 봉인탄(shell strong)].
# 키: HA·HB 블랙홀 · HU 허리케인 storm dict · WO [입구, 출구] · G · fu [층 1, 2, 3] 탱크(초) · RING (x, y, r) 보기용.
# python t158c_g.py <seed> <secs> -> t158c_p_<seed>.json (첫 바퀴: 바탕 + 층 1까지)   env: NE(다발) HLO·HHI(창 목표) NHA(블랙홀 A 후보 수)
import sys, json, time, math, copy, os, numpy as np, t158c_fast as F
W, H = int(os.environ.get('W148', 1600)), int(os.environ.get('H148', 900)); MF = int(os.environ.get('MF148', 900)); FAIL = {}; PER = F.PER; V_ = np.array; M = F.M
NE = int(os.environ.get('NE', 4000)); HLO, HHI = float(os.environ.get('HLO', .15)), float(os.environ.get('HHI', .22)); NHA = int(os.environ.get('NHA', 10))
PM, MG = 0, 1
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return V_([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=50): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1; return None
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def full(l, mode=3, elA='ans', elB='ans', off=()):
    """mode 1·2·3 = 층. elA/elB = 'ans' | None | 틀린 요소 dict. off = 능력 무효로 볼 (키, 번호) 목록(관여 검사)."""
    l = copy.deepcopy(l); ha = l.pop('HA', None); hb = l.pop('HB', None); hu = l.pop('HU', None); wo = l.pop('WO', None); wr = l.pop('WR', None); fu = l.pop('fu', [.6, .6, .6])
    for k in ('_i', 'RING', 'S'): l.pop(k, None)
    for k in ('planets', 'turret', 'storm', 'worm', 'clouds'): l[k] = [x for x in l.get(k, []) if x]
    def add(el):
        for k, v in el.items(): l[k] = list(l.get(k, [])) + copy.deepcopy(list(v))
    if mode >= 2:
        if elA == 'ans' and hu: l['storm'] += [copy.deepcopy(hu)]
        elif isinstance(elA, dict): add(elA)
    if mode == 3:
        if elB == 'ans' and wo: l['worm'] += [dict(p=tuple(wo[0]), partner=1, off=(0., 0.), **({'r': wr} if wr else {})), dict(p=tuple(wo[1]), partner=-1, exit=True, off=(0., 0.))]
        elif isinstance(elB, dict): add(elB)
    if mode == 1 and ha: l['tess'] = dict(hole=[tuple(ha)], room=None, points=[])
    if mode == 2 and hb: l['tess'] = dict(hole=[tuple(hb)], room=None, points=[])
    for k, i in off: l[k][i] = dict(l[k][i], item='ability_off')
    l['fuel'] = fu[mode-1]
    return l
TGT = {1: 17, 2: 17, 3: 1}
def go(l, X, mode=3, maxf=MF, elA='ans', elB='ans', off=(), **kw): return F.run(full(l, mode, elA, elB, off), *X, maxf=maxf, **kw)
def trc(q, e=0): return V_([(a[0][e], a[1][e], a[2][e], a[3][e]) for a in q['tr']])
def xy(l, s, mode=3, **kw): q = go(l, [[v] for v in s], mode, trace=True, **kw); return q, trc(q)
def side(T, k, off): h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*V_([-math.sin(h), math.cos(h)]), math.degrees(h)
def tk(l, m): return int(round(l['fu'][m-1]*60))
LS = np.arange(0, PER, 8)
def grid1(l, m=1, sA=6, nA=36, sN=3, Ls=None, **kw):  # 층 m 밀기 격자 L x A x N -> 이긴 bool (nL, nA, nN)
    LS_ = LS if Ls is None else Ls; t = tk(l, m); As = np.arange(0, nA*sA, sA); Ns = np.arange(3, t + 1, sN)
    LL, AA, NN = [x.ravel() for x in np.meshgrid(LS_, As, Ns, indexing='ij')]
    q = go(l, [LL, AA, NN], m, **kw); return (q['res'] == TGT[m]).reshape(len(LS_), len(As), len(Ns))
LC = np.arange(0, PER, 16)
def gc(l, m=1, **kw): return grid1(l, m, sA=8, nA=27, sN=4, Ls=LC, **kw)  # 거친 격자(창 빨리 재기)
def wd(w): return 0 if HLO <= w <= HHI else min(abs(w - HLO), abs(w - HHI))
def idle(l, m, **kw): return int((go(l, [np.arange(0, PER, 2), 0, 0], m, 1400, **kw)['res'] == TGT[m]).sum())
def st0(r):
    U = r.uniform
    return dict(ship=rd((U(70, 170), U(260, 640))), v0=rd(U(160, 240)*u(U(-14, 14))), wb=(0, 0, W, H), margin=140., vmax=float(round(U(380, 460))),
                planets=[], turret=[], fu=[round(U(.45, .8), 2), .3, round(U(.5, .9), 2)])
def path(l, m=1, s=(0, 0, 0)):
    q, T = xy(l, list(s), m); e = len(T) if q['res'][0] == 0 else int(q['fr'][0]); return T[:e]
def st_bodies(r, l):  # 행성 M(허리케인 공전 중심, 층 2) + 거대 플레어 마그네타: 방치 길 곁
    for _ in range(10):
        T = path(l); ks = [k for k in range(100, min(len(T), 330)) if inb(T[k], 160)]
        if not ks: no('b0'); return None
        k = int(r.choice(ks)); R, gr = M.PLANET[1][:2]; p, _ = side(T, k, r.choice([-1, 1])*r.uniform(R + 70, gr))
        if not inb(p, R + 120) or dist(p, l['ship']) < 350: no('b1'); continue
        ks2 = [k2 for k2 in range(50, min(len(T), 260)) if inb(T[k2], 120) and abs(k2 - k) > 40]
        if not ks2: no('b2'); continue
        k2 = int(r.choice(ks2)); c2 = int(r.integers(0, 2)); R2 = M.PLANET[c2][0]; p2, _ = side(T, k2, r.choice([-1, 1])*r.uniform(R2 + 90, R2 + 230))
        if not inb(p2, R2 + 40) or dist(p2, p) < 300 or dist(p2, l['ship']) < 220: no('b3'); continue
        l['planets'] = [dict(p=rd(p), cls=1), dict(p=rd(p2), cls=c2, ab='magnetar', strong=True, spin=int(r.choice([-1, 1])), phase=round(float(r.uniform(0, 15)), 2))]
        sv = np.isin(go(l, [LS, 0, 0], 1, 700)['res'], (0, 4)).mean()
        if sv < .5: no('b4'); l['planets'] = []; continue
        return True
    return None
def st_turrets(r, l):  # 연사 빔이 출발 직후 길을 가로지름, 확산 봉인탄은 밀기 자리(길 위 앞쪽)에서 터짐
    for _ in range(12):
        T = path(l); ks = [k for k in range(int(os.environ.get("LK0", 12)), min(len(T), int(os.environ.get("LK1", 50)))) if inb(T[k], 80)]
        if not ks: no('t0'); return None
        k = int(r.choice(ks)); dk = int(r.integers(int(os.environ.get("DK0", 35)), int(os.environ.get("DK1", 90)))); k1 = min(len(T) - 1, k + dk); dv = V_(T[k1, :2]) - V_(T[k, :2]); Ld = float(np.hypot(*dv))
        if Ld < 40: no('t0b'); continue
        a0 = math.degrees(math.atan2(dv[1], dv[0])); sg = r.choice([-1, 1]); ang = a0 + sg*r.uniform(float(os.environ.get("AG0", 4)), float(os.environ.get("AG1", 20)))  # 연사 빔이 길을 얕게 따라감 -> 빔 안에 오래 있음
        tp = V_(T[k, :2]) - r.uniform(90, 200)*u(ang)
        if not inb(tp, 30) or any(dist(tp, q['p']) < 130 for q in l['planets']) or np.hypot(*(T[:, :2] - tp).T).min() < 45: no('t1'); continue
        las = dict(kind='laser', p=rd(tp), aim=round(ang, 2), reach=round(dist(tp, T[k1]) + r.uniform(20, 80), 1), period=240, phase=round(float(r.uniform(0, 4)), 3), strong=True)
        ks2 = [k2 for k2 in range(40, min(len(T), 170)) if inb(T[k2], 100) and abs(k2 - k) > 15]
        if not ks2: no('t2'); continue
        k2 = int(r.choice(ks2)); c = V_(T[k2, :2]) + r.uniform(0, 35)*u(r.uniform(0, 360)); bp = c + r.uniform(160, 260)*u(r.uniform(0, 360))
        if not inb(bp, 30) or dist(bp, tp) < 120 or any(dist(bp, q['p']) < 130 for q in l['planets']): no('t3'); continue
        sh = dict(kind='shell', p=rd(bp), aim=round(math.degrees(math.atan2(c[1] - bp[1], c[0] - bp[0])), 2), reach=round(dist(bp, c), 1), period=240, phase=round(float(r.uniform(0, 4)), 3), strong=True)
        l['turret'] = [las, sh]; l['_i'] = dict(kl=int(k1), kb=int(k2))
        try: sv = go(l, [LS, 0, 0], 1, 700)['res']
        except AssertionError: no('t4'); continue
        k_ = np.isin(sv, (0, 4)).mean()
        if not (.25 < k_ < .7): no('t5'); continue
        return True
    l['turret'] = []; return None
def window(G):  # 출발 창 = 이긴 칸이 하나라도 있는 L 비율
    return float(G.any(axis=(1, 2)).mean())
def st_holeA(r, l):  # 블랙홀 A: 밀기 다발(이긴 길 후보)이 지나고 방치 다발이 안 지나는 칸 -> 창 HLO~HHI에 가장 가까운 자리
    t = tk(l, 1); n = NE; kl = l['_i']['kl']; a1 = min(210, kl + 90)
    X = [r.integers(0, PER, n), r.integers(kl + 4, a1, n), r.integers(3, t + 1, n)]  # 늦은 밀기(연사 빔을 지난 뒤) 다발
    Xe = [r.integers(0, PER, n), r.integers(0, kl + 1, n), r.integers(3, t + 1, n)]  # 이른 밀기(빔 앞에서 밀어 피함) 다발 -> 그 길이 가는 칸은 피함
    q = go(l, X, 1, 700, trace=True); tr = q['tr']; qe = go(l, Xe, 1, 700, trace=True); te = qe['tr']; Xi = [LS, np.zeros(len(LS), int), np.zeros(len(LS), int)]; qi = go(l, Xi, 1, 900, trace=True); ti = qi['tr']
    c = 40; GX, GY = W//c + 1, H//c + 1
    def dens(q, tr, nn):
        seen = np.zeros((nn, GX, GY), bool)
        for f in range(0, len(tr), 3):
            x, y = tr[f][0], tr[f][1]; ok = (x > 0) & (x < W) & (y > 0) & (y < H) & ((q['res'] == 0) | (q['fr'] > f)); i = np.nonzero(ok)[0]
            seen[i, (x[i]//c).astype(int), (y[i]//c).astype(int)] = True
        return seen.sum(0)/nn
    Dp = dens(q, tr, n) - float(os.environ.get('EW', 1.0))*dens(qe, te, n); Di = dens(qi, ti, len(LS)); Dd = Di.copy()
    for _ in range(int(os.environ.get('HDIL', 6))): E_ = Dd.copy(); E_[1:] += Dd[:-1]; E_[:-1] += Dd[1:]; E_[:, 1:] += Dd[:, :-1]; E_[:, :-1] += Dd[:, 1:]; Dd = E_
    cand = [(Dp[i, j], (i*c + c/2, j*c + c/2)) for i in range(GX) for j in range(GY) if Dd[i, j] == 0 and .004 < Dp[i, j] and inb((i*c + c/2, j*c + c/2), 70)]
    cand = [x for x in cand if dist(x[1], l['ship']) > 320 and all(dist(x[1], p['p']) > M.PLANET[p['cls']][0] + 80 for p in l['planets'])]
    if not cand: return no('ha0')
    cand.sort(key=lambda x: abs(x[0] - .05)); best = None
    for _, p in cand[:NHA]:
        l2 = dict(copy.deepcopy(l), HA=rd(p))
        if idle(l2, 1): no('hai'); continue
        G = gc(l2); w = window(G); d = wd(w)
        if best is None or d < best[0]: best = (d, l2, w)
        if d == 0: break
    if best is not None and os.environ.get('DBG'): print('haw-best', round(best[2], 3), flush=True)
    if best is None or best[0] > float(os.environ.get('HTOL', .25)) or best[2] < .05: return no('haw')
    return best[1], best[2]
def tune1(r, l, w, n=int(os.environ.get('NT', 30))):  # 확산 봉인탄 터질 자리를 이긴 밀기 시작 자리로, 연사 위상·길이 흔들기 -> 창 HLO~HHI
    best = (wd(w), l, w)
    for it in range(n):
        if best[0] == 0: break
        l2 = copy.deepcopy(best[1]); G = gc(l2); idx = np.argwhere(G)
        if len(idx) == 0: break
        k = int(r.random()*4)
        if k < 2:  # 봉인탄: 이긴 칸 하나의 밀기 시작 프레임 자리에서 터지게
            i = idx[r.integers(len(idx))]; L, A = int(LC[i[0]]), int(i[1]*8)
            q, T = xy(l2, [L, A, int(3 + i[2]*4)], 1); A = min(A + int(r.integers(-10, 25)), len(T) - 1)
            if A < 1: continue
            c = V_(T[A, :2]) + r.uniform(0, 30)*u(r.uniform(0, 360)); bp = c + r.uniform(150, 260)*u(r.uniform(0, 360))
            if not inb(bp, 30) or any(dist(bp, q_['p']) < 130 for q_ in l2['planets']) or dist(bp, l2['turret'][0]['p']) < 100: continue
            l2['turret'][1] = dict(l2['turret'][1], p=rd(bp), aim=round(math.degrees(math.atan2(c[1] - bp[1], c[0] - bp[0])), 2), reach=round(dist(bp, c), 1),
                                  phase=round(float(r.uniform(0, 4)), 3))
        elif k == 3:  # 마그네타를 이긴 길 곁으로(SGR·거대 링이 더 끊게)
            i = idx[r.integers(len(idx))]; q, T = xy(l2, [int(LC[i[0]]), int(i[1]*8), int(3 + i[2]*4)], 1); e = len(T) if q['res'][0] == 0 else int(q['fr'][0])
            if e < 60: continue
            f = int(r.integers(30, e)); pm = l2['planets'][MG]; R2 = M.PLANET[pm['cls']][0]; p2, _ = side(T, f, r.choice([-1, 1])*r.uniform(R2 + 60, R2 + 170))
            if not inb(p2, R2 + 40) or dist(p2, l2['planets'][PM]['p']) < 260 or dist(p2, l2['ship']) < 200 or (l2.get('HA') and dist(p2, l2['HA']) < 200): continue
            l2['planets'][MG] = dict(pm, p=rd(p2), phase=round(float(r.uniform(0, 15)), 2))
        else:  # 연사 빔 길이·각
            t0 = l2['turret'][0]; l2['turret'][0] = dict(t0, aim=round(t0['aim'] + r.uniform(-6, 6), 2), reach=round(max(60, t0['reach'] + r.uniform(-40, 60)), 1))
        try: w2 = window(gc(l2))
        except AssertionError: continue
        if idle(l2, 1): continue
        if wd(w2) < best[0]: best = (wd(w2), l2, w2)
    return best
L2 = np.arange(0, PER, 4)
def sweep2(l, elA='ans', maxf=MF, trace=False): return go(l, [L2, 0, 0], 2, maxf, elA=elA, trace=trace)
def st_hu(r, l):  # ● 허리케인: 행성 M 둘레 공전(주기 3600 약수). 고리가 L마다 다른 때 길에 닿아 갈래가 생기는지
    pm = l['planets'][PM]['p']; q0 = sweep2(l, None, 700, True); tr = q0['tr']
    sv = np.nonzero(~np.isin(q0['res'], (15, 6)) | (q0['fr'] > 200))[0]
    if len(sv) == 0: return no('hu0')
    for _ in range(12):
        i = int(r.choice(sv)); e = len(tr) if q0['res'][i] == 0 else int(q0['fr'][i]); T = V_([(tr[f][0][i], tr[f][1][i]) for f in range(e)])
        if len(T) < 30: no('hu0b'); continue
        dd = np.hypot(T[:, 0] - pm[0], T[:, 1] - pm[1]); dmin = float(dd.min())
        if dmin > 260: no('hu0c'); continue
        rr = float(r.uniform(float(os.environ.get('HR0', 28)), float(os.environ.get('HR1', 45)))); Ro = max(50 + rr*1.2 + 30, dmin + float(r.uniform(-25, 35))); P = int(r.choice([240, 300, 360, 450, 600, 720, 900])); sg = r.choice([-1, 1])
        hu = dict(p=rd(pm), r=round(rr, 1), strong=True, spin=int(r.choice([-1, 1])), orbit=(pm[0], pm[1], round(Ro, 1), round(sg*2*math.pi*60/P, 6), round(float(r.uniform(0, 6.283)), 3)))
        l2 = dict(l, HU=hu); q = sweep2(l2, 'ans', 700, True)
        ch = (q['res'] != q0['res']) | (np.abs(np.where(q['res'] > 0, q['fr'], 0) - np.where(q0['res'] > 0, q0['fr'], 0)) > 3)
        if os.environ.get('DBG'): print('ch', round(float(ch.mean()), 3), 'surv', len(sv), flush=True)
        if not (float(os.environ.get('CH0', .15)) < ch.mean() < .8): no('hu1'); continue
        return l2, q, q0
    return no('hu2')
def st_holeB(r, l, q, q0):  # 블랙홀 B: 허리케인이 바꾼 길만 가는 칸 -> 창(L 비율) HLO~HHI
    c = 40; GX, GY = W//c + 1, H//c + 1
    def seen(q):
        tr = q['tr']; n = len(q['res']); S = np.zeros((n, GX, GY), bool)
        for f in range(0, len(tr), 3):
            x, y = tr[f][0], tr[f][1]; ok = (x > 0) & (x < W) & (y > 0) & (y < H) & ((q['res'] == 0) | (q['fr'] > f)); i = np.nonzero(ok)[0]
            S[i, (x[i]//c).astype(int), (y[i]//c).astype(int)] = True
        return S
    S = seen(q); D = S.mean(0); D0 = seen(q0).any(0).astype(float); Dd = D0.copy()
    for _ in range(int(os.environ.get('HDIL', 6))): E_ = Dd.copy(); E_[1:] += Dd[:-1]; E_[:-1] += Dd[1:]; E_[:, 1:] += Dd[:, :-1]; E_[:, :-1] += Dd[:, 1:]; Dd = E_
    ha = l.get('HA'); cand = [(D[i, j], (i*c + c/2, j*c + c/2)) for i in range(GX) for j in range(GY) if Dd[i, j] == 0 and .08 < D[i, j] < .4 and inb((i*c + c/2, j*c + c/2), 70)]
    cand = [x for x in cand if dist(x[1], l['ship']) > 320 and dist(x[1], ha) > 250 and all(dist(x[1], p['p']) > M.PLANET[p['cls']][0] + 80 for p in l['planets'])]
    if not cand: return no('hb0')
    cand.sort(key=lambda x: abs(x[0] - .2)); best = None
    for _, p in cand[:NHA]:
        l2 = dict(copy.deepcopy(l), HB=rd(p)); wv = sweep2(l2)['res'] == 17; w = float(wv.mean())
        if (sweep2(l2, None)['res'] == 17).any(): no('hbn'); continue  # 허리케인 없이 문 B 0
        d = wd(w)
        if best is None or d < best[0]: best = (d, l2, w)
        if d == 0: break
    if best is None or best[0] > .02: return no('hbw')
    return best[1], best[2]
def inv1(l, G=None):  # 층 1 관여: 연사·확산·마그네타를 원본(능력 무효)으로 -> 이긴 칸이 바뀐 비율
    G = grid1(l) if G is None else G; n0 = max(1, int(G.sum())); out = {}
    for name, key in (('laser', ('turret', 0)), ('shell', ('turret', 1)), ('mgr', ('planets', MG))):
        G2 = grid1(l, off=(key,)); out[name] = round(float((G ^ G2).sum())/n0, 2)
    return out
def bands1(l, G):  # 층 1 이긴 칸의 L 띠(이긴 L 묶음 길이, 8f 칸) — 가장 긴 묶음
    w = G.any(axis=(1, 2)); runs = []; k = 0
    for v in list(w) + [False]:
        if v: k += 1
        elif k: runs.append(k*8); k = 0
    return sorted(runs)[-3:]
L1 = []
def gen(seed, secs):
    r = np.random.default_rng(seed); t0 = time.time(); out = []
    while time.time() - t0 < secs:
        l = st0(r)
        if not st_bodies(r, l) or not st_turrets(r, l): continue
        res = st_holeA(r, l)
        if not res: continue
        l, w = res; d, l, w = tune1(r, l, w)
        if os.environ.get('DBG'): print('tuned', round(w, 3), flush=True)
        if d > .01: no('tun'); continue
        G = grid1(l); w = window(G)
        if wd(w) > .015: no('fine'); continue
        iv = inv1(l, G)
        if min(iv['laser'], iv['shell']) < .3: no('inv'); continue
        info = dict(w1=round(w, 3), inv1=iv, band1=bands1(l, G), n1=int(G.sum())); L1.append(dict(copy.deepcopy(l), _i=info)); print('L1', info, flush=True)
        for _ in range(int(os.environ.get('N2', 6))):
            h = st_hu(r, l)
            if not h: continue
            hb = st_holeB(r, *h)
            if hb: break
        else: hb = None
        if not hb: no('L2'); continue
        l, w2 = hb
        if gc(l).any() is False or idle(l, 1): no('l1x'); continue
        info.update(w2=round(w2, 3)); l['_i'] = info; out.append(l)
        print('ok', len(out), info, flush=True)
    return out
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); out = gen(seed, secs)
    json.dump(L1, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f't158c_l1_{seed}.json'), 'w'), indent=0)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f't158c_p_{seed}.json'), 'w'), indent=0)
    print('seed', seed, 'found', len(out), 'FAIL', dict(sorted(FAIL.items(), key=lambda x: -x[1])))
# --- 첫 바퀴 실험: 층 2도 밀기 판(출발 L만으로는 연사가 L 58%를 끊어 허리케인 갈래가 L 전체의 ≤ 8% — 창 15% 못 감) ---
def dens_(q, c=40):
    tr = q['tr']; n = len(q['res']); GX, GY = W//c + 1, H//c + 1; S = np.zeros((n, GX, GY), bool)
    for f in range(0, len(tr), 3):
        x, y = tr[f][0], tr[f][1]; ok = (x > 0) & (x < W) & (y > 0) & (y < H) & ((q['res'] == 0) | (q['fr'] > f)); i = np.nonzero(ok)[0]
        S[i, (x[i]//c).astype(int), (y[i]//c).astype(int)] = True
    return S.mean(0)
def dil(D, k):
    for _ in range(k): E_ = D.copy(); E_[1:] += D[:-1]; E_[:-1] += D[1:]; E_[:, 1:] += D[:, :-1]; E_[:, :-1] += D[:, 1:]; D = E_
    return D
def st_hu2(r, l):  # 밀기 판 허리케인: 행성 M 둘레 공전, 반지름 = 밀기 다발이 M에 가장 가까이 가는 거리 곁
    pm = l['planets'][PM]['p']; t = tk(l, 2); n = 1500; X = [r.integers(0, PER, n), r.integers(0, 211, n), r.integers(3, t + 1, n)]
    q0 = go(l, X, 2, 700, elA=None, trace=True); tr = q0['tr']
    sv = np.nonzero((q0['res'] == 0) | (q0['fr'] > 120))[0]
    if len(sv) == 0: return no('h2z')
    for _ in range(int(os.environ.get('NH2', 20))):
        i = int(r.choice(sv)); e = len(tr) if q0['res'][i] == 0 else int(q0['fr'][i])
        if e < 40: no('h2a'); continue
        T = V_([(tr[f][0][i], tr[f][1][i]) for f in range(e)]); dmin = float(np.hypot(T[:, 0] - pm[0], T[:, 1] - pm[1]).min())
        if dmin > 280: no('h2b'); continue
        rr = float(r.uniform(30, 55)); Ro = max(50 + rr*1.2 + 30, dmin + float(r.uniform(-25, 35))); P = int(r.choice([240, 300, 360, 450, 600, 720, 900])); sg = r.choice([-1, 1])
        hu = dict(p=rd(pm), r=round(rr, 1), strong=True, spin=int(r.choice([-1, 1])), orbit=(pm[0], pm[1], round(Ro, 1), round(sg*2*math.pi*60/P, 6), round(float(r.uniform(0, 6.283)), 3)))
        l2 = dict(l, HU=hu); q = go(l2, X, 2, 700, trace=True)
        D = dens_(q); D0 = dil(dens_(q0), int(os.environ.get('HDIL2', 2))); S_ = D - 3*D0
        cand = [(S_[a, b], ((a + .5)*40, (b + .5)*40)) for a in range(D.shape[0]) for b in range(D.shape[1]) if S_[a, b] > .001 and inb(((a + .5)*40, (b + .5)*40), 70)]
        cand = [x for x in cand if dist(x[1], l['ship']) > 320 and (not l.get('HA') or dist(x[1], l['HA']) > 250) and all(dist(x[1], p['p']) > M.PLANET[p['cls']][0] + 80 for p in l['planets'])]
        if not cand: no('h2c'); continue
        cand.sort(key=lambda x: -x[0]); best = None
        for _, p in cand[:NHA]:
            l3 = dict(copy.deepcopy(l2), HB=rd(p))
            if gc(l3, 2, elA=None).any(): no('h2n'); continue
            if (go(l3, [L2, 0, 0], 2, 1400)['res'] == 17).any(): no('h2i'); continue
            w = window(gc(l3, 2)); d = wd(w)
            if os.environ.get('DBG'): print('w2', round(w, 3), flush=True)
            if best is None or d < best[0]: best = (d, l3, w)
            if d == 0: break
        if best and best[0] <= .03: return best[1], best[2]
        no('h2w')
    return None
