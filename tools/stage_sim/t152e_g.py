# T152e Stage 135 퍼즐 생성기(설계 (A) "일부러 맞기"): 출발 → 연사 줄 박자 → 밀기 1 → 극저온탄(길을 거슬러 쏨)에 맞아 45f 멈춤 + 서리
#  → 역중력건이 뒤집은 동안 행성 L 곁(원본 L이면 끌려 떨어짐) → 밀기 2 → 강화 블루 제트 빔 → 초대질량 블랙홀 고리 밖 → 웜홀 입구(= 임시 Goal).
# S = [L, a1, N1, g, N2]. planets = [L(cls 2), BLUE], turret = [연사, 역중력건(목표 0), 극저온], smbh = [1].
# python t152e_g.py gen|opt <seed> <secs> [in.json ...] → t152e_p_<seed>.json
import sys, json, time, math, copy, os, numpy as np, t152e_fast as F
W, H = 1340, 756; MF = 900; FAIL = {}; PER = F.PER; V_ = np.array; LP, BL = 0, 1; MODE = os.environ.get('MODE', 'A')
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=60): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
R_ = lambda p: F.M.PLANET[p['cls']][0]
def go(l, X, maxf=MF, **kw): return F.run(l, *X, maxf=maxf, **kw)
def xy(l, S, maxf=MF): q = go(l, S, maxf, trace=True); return q, V_([(a[0][0], a[1][0], a[2][0], a[3][0]) for a in q['tr']])
def side(T, k, off): h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*V_([-math.sin(h), math.cos(h)]), math.degrees(h)
def alive(q, upto=None): return q['res'][0] == 0 or (q['res'][0] == 1) or (upto is not None and q['fr'][0] > upto)
def near(T, c): return int(np.argmin(np.hypot(*(T[:, :2] - V_(c)).T)))
def hd(T, k): return math.degrees(math.atan2(T[k, 3], T[k, 2]))
def sweep(l, S, t, per, step=3):
    out = []
    for d in range(0, per, step): t['phase'] = round(d/60, 4); out.append(go(l, S))
    return out
def runs(m):
    n = len(m); best = (0, -1)
    for i in range(n):
        if m[i] and not m[i-1]:
            j = i
            while m[j % n] and j - i < n: j += 1
            best = max(best, (j - i, (i + (j - i)//2) % n))
    return best[1], best[0]
def ok(l):
    P = l['planets']; p = [z['p'] for z in P]; T = l['turret']; body = [t['p'] for t in T]; G = l.get('G'); B = [s['p'] for s in l['smbh']]
    return all(inb(z, R_(P[i]) + 12) for i, z in enumerate(p)) and inb(l['ship'], 60) and all(inb(b, 30) for b in body) and all(inb(b, 70) for b in B) \
        and all(dist(p[i], p[j]) > R_(P[i]) + R_(P[j]) + 90 for i in range(len(p)) for j in range(i)) and all(dist(b, z) > R_(P[i]) + 45 for b in body for i, z in enumerate(p)) \
        and all(dist(body[i], body[j]) > 70 for i in range(len(body)) for j in range(i)) and all(dist(b, l['ship']) > 90 for b in body) \
        and all(dist(s, z) > 186 + R_(P[i]) + 30 for s in B for i, z in enumerate(p)) and all(dist(s, b) > 200 for s in B for b in body) \
        and .25 <= l['fuel'] <= .95 and 330 <= l['vmax'] <= 620 and (G is None or (inb(G, 50) and all(dist(G, z) > R_(P[i]) + 60 for i, z in enumerate(p)) and all(dist(G, s) > 200 for s in B) and G[0] > 700))
def gen(r):
    U = r.uniform; sg = lambda: float(r.choice([-1, 1]))
    l = dict(ship=rd((U(80, 130), U(160, 600))), v0=rd(U(150, 220)*u(U(-25, 25))), wb=(0, 0, W, H), fuel=round(U(.4, .85), 2), margin=160., vmax=float(round(U(380, 560))), planets=[], turret=[], smbh=[]); t = l['fuel']*60
    S = [0, int(U(0, 20)), int(U(.3, .6)*t), 0, 0]; q, T = xy(l, S)
    ks = [k for k in range(22, min(len(T) - 2, 90)) if inb(T[k], 110)]
    if not ks: return no('las0')
    k = int(r.choice(ks)); a_ = hd(T, k) + sg()*U(60, 120); d = U(150, 260); p = T[k, :2] + d*u(a_)
    la = dict(kind='laser', p=rd(p), aim=round(math.degrees(math.atan2(T[k, 1] - p[1], T[k, 0] - p[0])), 2), reach=round(d + U(50, 140), 1), period=240, phase=0.0, strong=True); l['turret'].append(la)
    hit = V_([x['res'][0] == 15 for x in sweep(l, S, la, 240, 3)])
    if not .2 <= hit.mean() <= .45: return no('las1')
    c, n = runs(~hit)
    if n < 10: return no('las2')
    la['phase'] = round(3*c/60, 4); q, T = xy(l, S); e1 = S[1] + S[2]
    # 극저온: 밀기 1 뒤 길 앞쪽에서 길을 거슬러 쏨(A) — 맞는 위상 띠가 넓게
    ks = [k for k in range(e1 + 8, min(len(T) - 2, e1 + 70)) if inb(T[k], 120)]
    if not ks: return no('cr0')
    k = int(r.choice(ks)); h = hd(T, k); d = U(170, 300); p = T[k, :2] + d*u(h + U(-30, 30))
    cr = dict(kind='freeze', p=rd(p), aim=round(math.degrees(math.atan2(T[k, 1] - p[1], T[k, 0] - p[0])), 2), reach=round(d + U(40, 120), 1), period=240, phase=0.0, strong=True)
    if not inb(p, 30): return no('cr1')
    l['turret'].append(cr); Q = sweep(l, S, cr, 240, 4); hit = V_([x['frz_n'][0] > 0 and alive(x, k + 60) for x in Q])
    if not float(os.environ.get('HLO', .2)) <= hit.mean() <= .92: return no('cr2')
    c, n = runs(hit)
    if n < 8: return no('cr3')
    cr['phase'] = round(4*c/60, 4); q, T = xy(l, S); kf = int(q['frz_f'][0])
    if q['frz_n'][0] == 0 or kf <= 0: return no('cr4')
    ks = [k for k in range(kf + 60, min(len(T) - 2, kf + 150)) if inb(T[k], 130)]
    if not ks: return no('L0')
    k = int(r.choice(ks)); p, _ = side(T, k, sg()*U(92, 170)); l['planets'].append(dict(p=rd(p), cls=2))
    if not inb(p, 80) or dist(p, l['ship']) < 220: return no('L1')
    if alive(go(l, S), k + 120): return no('L2')
    for _ in range(20):
        d = U(140, 230); gp = V_(p) + d*u(U(0, 360))
        if inb(gp, 40) and np.hypot(*(T[:k + 60, :2] - gp).T).min() > 90: break
    else: return no('gun0')
    gn = dict(kind='gun', p=rd(gp), aim=round(math.degrees(math.atan2(p[1] - gp[1], p[0] - gp[0])), 2), reach=round(d - 66, 1), period=360, phase=0.0, target=LP, up=False, strong=True); l['turret'].insert(1, gn)
    live = V_([alive(x, k + 90) for x in sweep(l, S, gn, 360, 4)])
    if not .12 <= live.mean() <= .6: return no('gun1' + ('lo' if live.mean() < .12 else 'hi'))
    c, n = runs(live)
    if n < 6: return no('gun2')
    gn['phase'] = round(4*c/60, 4); q, T = xy(l, S)
    if not alive(q, k + 90): return no('gun3')
    l0 = copy.deepcopy(l); l0['turret'][2]['item'] = 'ability_off'
    if MODE == 'A' and alive(go(dict(l, turret=l['turret'][:2]), S), k + 90) and alive(go(l0, S), k + 90): return no('A0')  # 안 맞아도·원본에 맞아도 지나가면 멈춤이 판단이 아님
    for _ in range(int(os.environ.get('TAILN', 8))):
        x = (tail_b if os.environ.get('ORD') == 'B' else tail)(r, l, S, T, p, e1, t)
        if x: return x
    return None
def tail(r, l, S, T, p, e1, t):
    U = r.uniform; sg = lambda: float(r.choice([-1, 1]))
    kL = near(T, p); l = copy.deepcopy(l); S = list(S); S[3] = max(0, kL - e1 + int(U(-15, 25))); S[4] = int(U(.4, 1)*(t - S[2]))
    q, T = xy(l, S)
    if not alive(q, kL + 80): return no('n2')
    # 강화 블루 제트: 길이 빔을 지나도록(빔 방향 ≈ 진행 방향)
    nsim = 0; DIV = float(os.environ.get('DIV', 0)); A0, A1_ = [float(x) for x in os.environ.get('BANG', '35,80').split(',')]
    if DIV:  # 3바퀴: 밀기 2 있는 길과 없는 길이 DIV px 넘게 갈라지는 첫 프레임부터 80f 안에만 빔을 둠
        S0 = list(S); S0[4] = 0; T0 = xy(l, S0)[1]; n_ = min(len(T), len(T0)); dv = np.hypot(*(T[:n_, :2] - T0[:n_, :2]).T)
        kd = [k_ for k_ in range(kL, n_) if dv[k_] > DIV]; kd0 = kd[0] if kd else (n_ if n_ < len(T) - 20 else -1)
        if kd0 < 0 or kd0 > len(T) - 30: return no('div0')
    for _ in range(int(os.environ.get('BLN', 80))):
        lo_, hi_ = (kd0, min(len(T) - 10, kd0 + 80)) if DIV else (kL + 25, min(len(T) - 10, kL + 140))
        j = int(U(lo_, hi_)) if hi_ > lo_ + 5 and nsim < 12 else -1
        if j < 0: break
        cls = int(r.integers(0, 2)); b0, gr = F.M.PLANET[cls][0], F.M.PLANET[cls][1]; dr = hd(T, j) + sg()*U(A0, A1_)
        if os.environ.get('BCEN') and u(dr)@(V_((W/2 + 150, H/2)) - T[j, :2]) < 0: dr = 2*hd(T, j) - dr  # 빔이 맵 가운데 쪽으로 밀게
        D = U(b0 + 30, gr*.9 - 30); bp = T[j, :2] - D*u(dr)
        if math.cos(math.radians(dr)) < float(os.environ.get('BLC', -2)): no('blc'); continue
        if not inb(bp, b0 + 20): no('blb'); continue
        if np.hypot(*(T[:, :2] - bp).T).min() < b0 + 40 or dist(bp, p) < 300: no('bln'); continue
        nsim += 1
        l2 = copy.deepcopy(l); l2['planets'].append(dict(p=rd(bp), cls=cls, ab='blue', strong=True, dir=round(dr % 360, 1))); q, T2 = xy(l2, S)
        if not (q['jet_f'][0] > 0 and beamk(l2, T2) > kL): no('blj'); continue
        if not alive(q, j + 60): no('bla%d' % q['res'][0]); continue
        if sum(inb(T2[k_], 150) for k_ in range(j + 20, min(len(T2), j + 220))) < 30: no('blo'); continue
        if any(beamk(l2, xy(l2, [S[0], S[1] + da, max(2, S[2] + dn), S[3] - da - dn, 0])[1]) >= 0 for da in (-8, 0, 8) for dn in (-6, 0, 6)): no('bl2'); continue  # 밀기 2 없이는 빔에 못 듦
        l = l2; T = T2; jx = j; break
    else: return no('bl0')
    if len(l['planets']) < 2: return no('bl1')
    jb = jx
    for _ in range(int(os.environ.get('BHN', 30))):
        kk = [k_ for k_ in range(jb + 20, min(len(T) - 10, jb + 220)) if inb(T[k_], 150)]
        if not kk: no('bhk'); break
        j = int(r.choice(kk))
        dd = U(*[float(x) for x in os.environ.get('BHD', '200,320').split(',')]); sp, _ = side(T, j, sg()*dd)
        if not inb(sp, 70): sp, _ = side(T, j, -(sp - T[j, :2])@V_([-T[j, 3], T[j, 2]])/np.hypot(T[j, 2], T[j, 3]))
        if not inb(sp, 70): no('bhb'); continue
        if any(dist(sp, q_['p']) < 186 + R_(q_) + 32 for q_ in l['planets']): no('bhp'); continue
        l2 = copy.deepcopy(l); l2['smbh'] = [dict(p=rd(sp), phase=round(U(0, 180), 1))]; q, T2 = xy(l2, S)
        if not alive(q, j + 80): no('bhd%d' % q['res'][0]); continue
        if np.hypot(*(T2[:, :2] - sp).T).min() <= 192: no('bhr'); continue
        l = l2; T = T2; break
    else: return no('bh0')
    if not l['smbh']: return no('bh1')
    js = near(T, l['smbh'][0]['p']); ks = [i for i in range(js + 15, min(len(T) - 2, js + 140)) if inb(T[i], 70) and T[i, 0] > 700]
    if not ks: return no('G0')
    for i in r.permutation(ks)[:10]:
        l['G'] = rd(T[i, :2])
        if not (ok(l) and go(l, S)['res'][0] == 1): continue
        S1 = list(S); S1[2] = 0; S1[3] += S[2]; S2 = list(S); S2[4] = 0
        if go(l, S1)['res'][0] == 1 or go(l, S2)['res'][0] == 1: no('Gpush'); continue
        if MODE == 'A' and go(dict(l, turret=l['turret'][:2]), S)['res'][0] == 1: no('Gfz'); continue
        return l, S
    return no('G1')
def tail_b(r, l, S, T, p, e1, t):  # 3바퀴 ORD=B: L → 밀기 2 → 초대질량 고리 밖 → (밀기 2 길이 갈라지는 곳) 블루 빔 → 빔이 웜홀 입구로 쏨
    U = r.uniform; sg = lambda: float(r.choice([-1, 1])); E = os.environ
    kL = near(T, p); l = copy.deepcopy(l); S = list(S); S[3] = max(0, kL - e1 + int(U(-15, 25))); S[4] = int(U(.4, 1)*(t - S[2]))
    q, T = xy(l, S)
    if not alive(q, kL + 80): return no('n2')
    for _ in range(int(E.get('BHN', 200))):
        kk = [k_ for k_ in range(kL + 20, min(len(T) - 10, kL + 200)) if inb(T[k_], 150)]
        if not kk: no('bhk'); break
        j = int(r.choice(kk)); dd = U(*[float(x) for x in E.get('BHD', '270,420').split(',')]); sp, _ = side(T, j, sg()*dd)
        if not inb(sp, 70): sp, _ = side(T, j, -(sp - T[j, :2])@V_([-T[j, 3], T[j, 2]])/np.hypot(T[j, 2], T[j, 3]))
        if not inb(sp, 70): no('bhb'); continue
        if any(dist(sp, q_['p']) < 186 + R_(q_) + 32 for q_ in l['planets']): no('bhp'); continue
        l2 = copy.deepcopy(l); l2['smbh'] = [dict(p=rd(sp), phase=round(U(0, 180), 1))]; q, T2 = xy(l2, S)
        if not alive(q, j + 100): no('bhd%d' % q['res'][0]); continue
        if np.hypot(*(T2[:, :2] - sp).T).min() <= 192: no('bhr'); continue
        l = l2; T = T2; break
    else: return no('bh0')
    if not l['smbh']: return no('bh1')
    kb = near(T, l['smbh'][0]['p']); DIV = float(E.get('DIV', 40)); A0, A1_ = [float(x) for x in E.get('BANG', '35,80').split(',')]
    S0 = list(S); S0[4] = 0; T0 = xy(l, S0)[1]; n_ = min(len(T), len(T0)); dv = np.hypot(*(T[:n_, :2] - T0[:n_, :2]).T)
    kd = [k_ for k_ in range(kb, n_) if dv[k_] > DIV]; kd0 = kd[0] if kd else (n_ if n_ < len(T) - 20 else -1)
    if kd0 < 0 or kd0 > len(T) - 30: return no('div0')
    nsim = 0
    for _ in range(int(E.get('BLN', 600))):
        j = int(U(kd0, min(len(T) - 10, kd0 + 80))) if nsim < 16 and len(T) - 10 > kd0 + 5 else -1
        if j < 0: break
        cls = int(r.integers(0, 2)); b0, gr = F.M.PLANET[cls][0], F.M.PLANET[cls][1]; dr = hd(T, j) + sg()*U(A0, A1_); D = U(b0 + 30, gr*.9 - 60); bp = T[j, :2] - D*u(dr)
        if not inb(bp, b0 + 20): no('blb'); continue
        if np.hypot(*(T[:, :2] - bp).T).min() < b0 + 40 or dist(bp, p) < 300 or dist(bp, l['smbh'][0]['p']) < 186 + b0 + 32: no('bln'); continue
        nsim += 1
        l2 = copy.deepcopy(l); l2['planets'].append(dict(p=rd(bp), cls=cls, ab='blue', strong=True, dir=round(dr % 360, 1))); q, T2 = xy(l2, S); jf = beamk(l2, T2)
        if not (q['jet_f'][0] > 4 and jf > kb): no('blj'); continue
        if not alive(q, jf + 30): no('bla%d' % q['res'][0]); continue
        if any(beamk(l2, xy(l2, [S[0], S[1] + da, max(2, S[2] + dn), S[3] - da - dn, 0])[1]) >= 0 for da in (-8, 0, 8) for dn in (-6, 0, 6)): no('bl2'); continue
        ks = [i for i in range(jf + int(E.get('GJ0', 15)), min(len(T2) - 2, jf + 140)) if inb(T2[i], 70) and T2[i, 0] > 700]
        if not ks: no('G0'); continue
        for i in r.permutation(ks)[:10]:
            l2['G'] = rd(T2[i, :2])
            if not (ok(l2) and go(l2, S)['res'][0] == 1): continue
            S1 = list(S); S1[2] = 0; S1[3] += S[2]; S2 = list(S); S2[4] = 0
            if go(l2, S1)['res'][0] == 1 or go(l2, S2)['res'][0] == 1: no('Gpush'); continue
            if MODE == 'A' and go(dict(l2, turret=l2['turret'][:2]), S)['res'][0] == 1: no('Gfz'); continue
            if go(off(l2, ('planets', BL)), S)['res'][0] == 1: no('Gbl'); continue  # 빔을 끄면 못 닿는 자리만
            return l2, S
        no('G1')
    return no('bl0')
def samples(l, S, n=9600, seed=7, nL=48):
    r = np.random.default_rng(seed); Ls = np.arange(nL)*(PER//nL); m = n//nL; t = int(round(l['fuel']*60)); I = lambda a, b: r.integers(max(0, int(a)), max(int(a) + 1, int(b)), m)
    a1 = I(S[1]-50, S[1]+70); n1 = I(2, t + 1); return Ls, a1, n1, I(S[3]-30, S[3]+30), np.maximum(0, np.minimum(I(2, t + 1), t - n1))
def fl_(X): return [np.repeat(X[0], len(X[1]))] + [np.tile(x, len(X[0])) for x in X[1:]]
def res(l, X, key='res', **kw): return go(l, fl_(X), **kw)[key].reshape(len(X[0]), -1)
def z(X, i): X = list(X); X[i] = X[i]*0; return X
def off(l, k, it='ability_off'): l = copy.deepcopy(l); (l[k[0]][k[1]])['item'] = it; return l
def idle(l, step=4): return int((go(l, (np.arange(0, PER, step), 0, 0, 0, 0), 1300)['res'] == 1).sum())
BD = np.arange(-9, 10); KI = [x.ravel() for x in np.meshgrid(range(5), range(19), indexing='ij')]
def bands(l, S, code=1):
    k, i = KI; P = np.tile(V_(S, int), (len(k), 1)); d = BD[i]; P[np.arange(len(k)), k] += d; mv = (k == 1) | (k == 2); P[mv, 3] -= d[mv]; bad = (P[:, 1:] < 0).any(1); P[:, 1:] = np.maximum(P[:, 1:], 0); P[:, 0] %= PER
    q = go(l, P.T); out = []
    for h in ((q['res'] == code) & ~bad).reshape(5, 19):
        a = b = 9
        while h[9] and a > 0 and h[a-1]: a -= 1
        while h[9] and b < 18 and h[b+1]: b += 1
        out.append(int(b-a+1) if h[9] else 0)
    return out
def clip(x): return max(0., min(1., x))
def wins(X, w): i, j = np.where(w); return np.stack([X[0][i]] + [x[j] for x in X[1:]], 1)
def pick(l, V, k=16, m=300):
    sc = V_([(np.abs(V - v) <= (60, 9, 6, 9, 6)).all(1).sum() for v in V[:m]]); B = [(sum(min(x, 10) for x in b) + 4*min(min(b), 9), b, V[q].tolist()) for q in np.argsort(-sc)[:k] for b in [bands(l, V[q].tolist())]]; return sorted(B, reverse=True)
CH = [('las', ('turret', 0)), ('gun', ('turret', 1)), ('cr', ('turret', 2)), ('blue', ('planets', BL)), ('bh', ('smbh', 0))]
def beamk(l, T):  # 블루 빔 안에 처음 든 프레임(없으면 -1)
    b = l['planets'][BL]; b0, gr = F.M.PLANET[b['cls']][0], F.M.PLANET[b['cls']][1]; d = u(b['dir']); rel = T[:, :2] - V_(b['p']); al = rel@d; sd = np.abs(rel@V_([-d[1], d[0]]))
    k = np.nonzero((al >= b0) & (al < gr*F.M.BLUE_STRONG_REACH) & (sd < F.M.BLUE_STRONG_HALF_W))[0]; return int(k[0]) if len(k) else -1
def struct(l, S):  # 순서: 극저온 → L(밀기 2 시작이 L 곁 ±30f) → 블루 빔 → 초대질량 → Goal, 밀기 2가 비행 안에서 끝남
    q, T = xy(l, S); kL = near(T, l['planets'][LP]['p']); p2 = S[1] + S[2] + S[3]; fr = int(q['fr'][0]); jf = beamk(l, T); kb = near(T, l['smbh'][0]['p'])
    return int(q['res'][0] == 1) + int(S[1] + S[2] <= q['frz_f'][0] < kL) + int(abs(p2 - kL) <= 30) + int(p2 + S[4] < fr - 20 and S[4] >= 3) + (int(kL < kb < jf) + int(jf < fr - 4) if os.environ.get('ORD') == 'B' else int(kL < jf < kb) + int(kb < fr - 10))
def score(l, S, cur=0., n=9600):
    X = samples(l, S, n); q = go(l, fl_(X)); w = (q['res'] == 1).reshape(len(X[0]), -1); m = int(w.sum())
    if m < 12: return dict(s=m*1e-6, n=m)
    A = w.any(1); Lw = float(A.mean()); dens = float(m/A.sum()/w.shape[1]); idl = idle(l); fz = float((q['frz_n'].reshape(w.shape)[w] > 0).mean())
    dr = [float(((res(l, z(X, i)) == 1).any(1) & A).sum()/A.sum()) for i in (2, 4)]
    o = dict(n=m, Lw=round(Lw, 3), dens=round(dens, 4), idle=idl, fz=round(fz, 2), drop=[round(x, 2) for x in dr])
    s = min(1., (dens/.03)**.7)*clip(Lw/.15)*max(.05, 1 - 5*max(0, Lw - .27))*(.2 if idl else 1)*((.05 + .95*clip((fz - .3)/.65)) if MODE == 'A' else 1)
    for x in dr: s *= 1 - .85*x
    if s < cur: return dict(o, s=0)
    b = max(pick(l, wins(X, w)), key=lambda x: (struct(l, x[2]), x[0])); o['band'] = b[1]; o['sol'] = b[2]; o['st'] = struct(l, b[2]); s *= .3**(6 - o['st']); qq, T_ = xy(l, b[2]); o['vG'] = round(float(np.hypot(*T_[-1, 2:]))); s *= clip((min(b[1]) - 1)/8)*.75 + .25*clip(b[0]/86); s *= clip((o['vG'] - 250)/40)*.7 + .3; o['s'] = s
    if s < cur: return dict(o, s=0)
    ch = {}
    for nm, k in CH:
        w2 = res(off(l, k), X) == 1; lost = float((w & ~w2).sum()/m); new = float((w2 & ~w).sum()/m); ch[nm] = (round(lost, 2), round(new, 2), round(float(w2.any(1).mean()), 2))
        s *= .4 + .6*clip((lost + .5*new)/.3)
        if s < cur: return dict(o, s=0)
    o['ch'] = ch; o['s'] = s
    if s < cur: return dict(o, s=0)
    wd = wide(l); o['wide'] = wd
    s *= clip(wd['win']/.15)*max(.05, 1 - 5*max(0, wd['win'] - .27))*(.05 + .95*clip((wd['fz'] - .5)/.4))*(1 - .85*wd['d1'])*(1 - .85*wd['d2'])*(.2 if wd['idle'] else 1)
    if os.environ.get('FUSE'): fu = (o['sol'][2] + o['sol'][4])/(l['fuel']*60); o['fuse'] = round(fu, 2); s *= 1 if .7 <= fu <= .95 else .3  # 4바퀴: 해법 연료 70~95%
    o['s'] = s; return o
def wide(l, M=int(os.environ.get('WM', 300)), seed=3):  # 넓은 표본(t152e_wide.py와 같은 식, M 작게)
    r = np.random.default_rng(seed); t = int(round(l['fuel']*60)); n1 = r.integers(2, t + 1, M)
    X = [np.arange(0, 720, 4), r.integers(0, 151, M), n1, r.integers(0, 221, M), np.maximum(0, (r.random(M)*(t - n1 + 1)).astype(int))]
    q = go(l, fl_(X)); w = (q['res'] == 1).reshape(len(X[0]), -1); A = w.any(1)
    if not A.any(): return dict(win=0., fz=0., d1=1., d2=1., idle=idle(l, 2))
    d = [float(((res(l, z(X, k)) == 1).any(1) & A).sum()/A.sum()) for k in (2, 4)]
    return dict(win=round(float(A.mean()), 3), fz=round(float((q['frz_n'].reshape(w.shape)[w] > 0).mean()), 3), d1=round(d[0], 3), d2=round(d[1], 3), idle=idle(l, 2))
def mut(l, r, sc):
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 11))
        if k < 2: q = l['planets'][k]; q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2))
        elif k == 2: q = l['planets'][BL]; q['dir'] = round((q['dir'] + N(0, 4*sc)) % 360, 1)
        elif k < 6:
            q = l['turret'][k - 3]; q['phase'] = round((q['phase'] + N(0, .08*sc)) % (q['period']/60), 4)
            if r.random() < .5: q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2))
            if q['kind'] == 'gun':
                P = l['planets'][LP]['p']; d = dist(q['p'], P); q['aim'] = round(math.degrees(math.atan2(P[1] - q['p'][1], P[0] - q['p'][0])), 2); q['reach'] = round(d - 66, 1)
            else: q['aim'] = round(q['aim'] + N(0, 3*sc), 2)
        elif k == 6: q = l['smbh'][0]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2))
        elif k == 7: l['vmax'] = float(round(l['vmax'] + N(0, 10*sc))); l['fuel'] = round(float(l['fuel'] + N(0, .03*sc)), 2)
        elif k == 8: l['v0'] = rd(V_(l['v0']) + N(0, 4*sc, 2))
        else: l['G'] = rd(V_(l['G']) + N(0, 12*sc, 2))
    return l
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); K = int(os.environ.get('TOP', 6)); ng = it = 0
    if md == 'gen':
        C = []
        while time.time() - t0 < secs:
            ng += 1; x = gen(r)
            if not x: continue
            l, S = x; it += 1; o = score(l, S); C.append((o, l, o.get('sol', S))); print(len(C), round(o['s'], 4), {k_: o[k_] for k_ in ('Lw', 'n', 'fz', 'drop', 'idle', 'vG') if k_ in o}, flush=True)
        C.sort(key=lambda o: -o[0]['s']); pool = C[:K]; print('gen', ng, 'built', it, FAIL, round(time.time()-t0))
    else:
        pool = sorted([(score(l, S), l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))[:K]], key=lambda o: -o[0]['s'])[:K]; print([round(o[0]['s'], 4) for o in pool], round(time.time()-t0), flush=True)
        while time.time() - t0 < secs:
            i = int(r.integers(len(pool))); o, l, S = pool[i]; l2 = mut(l, r, r.choice([.3, 1, 2])); it += 1
            if not ok(l2): continue
            o2 = score(l2, S, o['s'])
            if o2['s'] > o['s']: pool[i] = (o2, l2, o2.get('sol', S)); print(it, round(o2['s'], 4), flush=True)
        pool.sort(key=lambda o: -o[0]['s']); print('it', it)
    json.dump(pool, open(f't152e_p_{seed}.json', 'w'))
    for o in pool[:int(os.environ.get('SHOW', 4))]: print(o[0], o[2])
