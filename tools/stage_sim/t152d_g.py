# T152d Stage 134 본 맵 생성기(테서랙트 일반): 연사 포대 줄 → 행성 L(역중력건이 뒤집은 동안만 비껴 지남) → [본 맵 1] 주황 블랙홀 /
#  [본 맵 2] ▲ 자기장 행성 → 반복 FRB → 극저온탄 둘 사이 → Goal. S = [L, a1, N1, g, N2] (본 맵 2).
# planets = [L(cls 2), FRB(strong), MAG(본 맵 2만)], turret = [연사, 역중력건(목표 0), 극저온, 극저온]. mode 0 = 답 없음, 1 = 본 맵 1(블랙홀, 연료 tf), 2 = 답.
# python t152d_g.py gen|opt <seed> <secs> [in.json ...] → t152d_p_<seed>.json
import sys, json, time, math, copy, os, numpy as np, t152d_fast as F
W, H = 1600, 756; MF = 900; FAIL = {}; PER = F.PER; V_ = np.array; LP, FB, MG = 0, 1, 2
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=60): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
R_ = lambda p: F.M.PLANET[p['cls']][0]
def full(l, mode=2):
    l = dict(l); l.pop('O', None); O = l.get('O_')
    if mode != 2 and len(l['planets']) > MG: l['planets'] = l['planets'][:MG]
    if mode == 1 and O: l['tess'] = dict(hole=[tuple(O)], room=None, points=[]); l['fuel'] = l['tf']
    l.pop('O_', None); return l
def go(l, X, mode=2, maxf=MF, **kw): return F.run(full(l, mode), *X, maxf=maxf, **kw)
def xy(l, S, mode=2, maxf=MF): q = go(l, S, mode, maxf, trace=True); return q, V_([(a[0][0], a[1][0], a[2][0], a[3][0]) for a in q['tr']])
def side(T, k, off): h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*V_([-math.sin(h), math.cos(h)]), math.degrees(h)
def alive(q, upto=None): return q['res'][0] == 0 or (q['res'][0] == 1) or (upto is not None and q['fr'][0] > upto)
def near(T, c): return int(np.argmin(np.hypot(*(T[:, :2] - V_(c)).T)))
def shell(r, T, k, d, kind, per, **kw):  # 프레임 k의 길 자리를 겨누는 포대(길과 a 도)
    h = math.degrees(math.atan2(T[k, 3], T[k, 2])); a_ = h + r.choice([-1, 1])*r.uniform(*kw.pop('ang', (60, 120))); p = T[k, :2] + d*u(a_)
    aim = math.degrees(math.atan2(T[k, 1] - p[1], T[k, 0] - p[0])); return dict(kind=kind, p=rd(p), aim=round(aim, 2), reach=round(d + r.uniform(50, 140), 1), period=per, phase=0.0, strong=True, **kw)
def sweep(l, S, t, per, mode=0, step=3, key='res'):  # 포대 t의 위상을 훑어 기본 입력 결과
    out = []
    for d in range(0, per, step):
        t['phase'] = round(d/60, 4); q = go(l, S, mode); out.append(q)
    return out
def runs(m):  # 참 칸의 가장 긴 고리 연속 구간(가운데 인덱스, 길이)
    n = len(m); best = (0, -1)
    for i in range(n):
        if m[i] and not m[i-1]:
            j = i
            while m[j % n] and j - i < n: j += 1
            best = max(best, (j - i, (i + (j - i)//2) % n))
    return best[1], best[0]
def ok(l):
    P = l['planets']; p = [z['p'] for z in P]; T = l['turret']; O = l['O_']; G = l.get('G'); body = [t['p'] for t in T]
    return all(inb(z, R_(P[i]) + 12) for i, z in enumerate(p)) and inb(l['ship'], 60) and inb(O, 90) and all(dist(O, z) > R_(P[i]) + 110 for i, z in enumerate(p) if i != MG) \
        and all(dist(p[i], p[j]) > R_(P[i]) + R_(P[j]) + 90 for i in range(len(p)) for j in range(i)) and all(inb(b, 30) for b in body) \
        and all(dist(b, z) > R_(P[i]) + 45 for b in body for i, z in enumerate(p)) and all(dist(body[i], body[j]) > 70 for i in range(len(body)) for j in range(i)) \
        and all(dist(b, l['ship']) > 90 for b in body) and .2 <= l['fuel'] <= .95 and l['fuel'] < l['tf'] <= 1.3 and 300 <= l['vmax'] <= 620 \
        and (G is None or (inb(G, 60) and all(dist(G, z) > R_(P[i]) + 50 for i, z in enumerate(p)) and all(dist(G, b) > 60 for b in body) and dist(G, O) > 120 and G[0] > 800))
def gen(r):
    U = r.uniform; sg = lambda: float(r.choice([-1, 1]))
    l = dict(ship=rd((U(80, 130), U(200, 560))), v0=rd(U(150, 220)*u(U(-20, 20))), wb=(0, 0, W, H), fuel=round(U(.5, .9), 2), margin=160., vmax=float(round(U(380, 600))), planets=[], turret=[]); t = l['fuel']*60
    l['tf'] = round(min(1.3, l['fuel'] + U(.15, .4)), 2); S = [0, int(U(0, 20)), int(U(.6, 1)*t), 0, 0]
    q, T = xy(l, S, 0)
    ks = [k for k in range(22, min(len(T) - 2, 90)) if inb(T[k], 110)]
    if not ks: return no('las0')
    k = int(r.choice(ks)); la = shell(r, T, k, U(150, 260), 'laser', 240); l['turret'].append(la)
    Q = sweep(l, S, la, 240, 0, 3); hit = V_([x['res'][0] == 15 for x in Q])
    if not .2 <= hit.mean() <= .45: return no('las1')
    c, n = runs(~hit)
    if n < 10: return no('las2')
    la['phase'] = round(3*c/60, 4); q, T = xy(l, S, 0)
    ks = [k for k in range(S[1] + S[2] + 15, min(len(T) - 2, S[1] + S[2] + 110)) if inb(T[k], 130) and T[k, 0] > l['ship'][0] + 200]
    if not ks: return no('L0')
    k = int(r.choice(ks)); p, _ = side(T, k, sg()*U(62 + 30, 62 + 110)); Lp = dict(p=rd(p), cls=2); l['planets'].append(Lp)
    if not inb(p, 80) or dist(p, l['ship']) < 220: return no('L1')
    q0 = go(l, S, 0)
    if alive(q0, k + 120): return no('L2')   # 원본(안 뒤집힘)이면 삼켜지거나 끌려 빠져야
    for _ in range(20):
        d = U(140, 230); a = U(0, 360); gp = V_(p) + d*u(a)
        if inb(gp, 40) and np.hypot(*(T[:k + 60, :2] - gp).T).min() > 90: break
    else: return no('gun0')
    gn = dict(kind='gun', p=rd(gp), aim=round(math.degrees(math.atan2(p[1] - gp[1], p[0] - gp[0])), 2), reach=round(d - 66, 1), period=360, phase=0.0, target=LP, up=False, strong=True); l['turret'].append(gn)
    Q = sweep(l, S, gn, 360, 0, 4); live = V_([alive(x, k + 90) for x in Q])
    if not .12 <= live.mean() <= .75: return no('gun1' + ('lo' if live.mean() < .12 else 'hi'))
    c, n = runs(live)
    if n < 6: return no('gun2')
    gn['phase'] = round(4*c/60, 4); q, T = xy(l, S, 0)
    if not alive(q, k + 90) or q['res'][0] == 15: return no('gun3')
    lt = dict(l, fuel=l['tf']); S1 = [0, k + int(U(-10, 40)), int(U(.6, 1)*l['tf']*60), 0, 0]; q1, T1 = xy(lt, S1, 0); _, Ti = xy(l, [0, 0, 0, 0, 0], 0)  # 본 맵 1: L 곁을 지난 뒤 밀어 블랙홀로(방치 길에서 300px 넘게)
    if not alive(q1, S1[1] + S1[2] + 40): return no('O0a')
    ks = [j for j in range(S1[1] + S1[2] + 15, min(len(T1) - 2, S1[1] + S1[2] + 200)) if inb(T1[j], 100) and dist(T1[j], p) > 200]
    if not ks: return no('O0')
    for j in r.permutation(ks)[:20]:
        l['O_'] = rd(T1[j, :2])
        if not idle(l, 1, 6): break
    else: return no('O1')
    l['S1'] = S1
    if len(T) < k + 60: return no('m2a')
    # 본 맵 2: L 뒤 자기장 행성(답) → 반복 FRB → 극저온 둘 → Goal. 단계마다 몇 번 다시 해 봄
    def pin(T_, jj, lo, hi, cls):  # 맵 안쪽 편에 놓기
        for sg_ in r.permutation([-1, 1]):
            p_, _ = side(T_, jj, sg_*U(lo, hi))
            if inb(p_, F.M.PLANET[cls][0] + 25): return p_
    for _ in range(12):
        l2 = copy.deepcopy(l); S2 = list(S); jj = int(U(k + 25, min(len(T) - 20, k + 160))); cls = int(r.integers(0, 2)); mp = pin(T, jj, 140, 230, cls)
        if mp is None: no('m2_0'); continue
        mg = dict(p=rd(mp), cls=cls, ab='mag', spin=int(sg())); l2['planets'] += [dict(p=(-3000., -3000.), cls=0), mg]
        for _k in range(8):
            S2[1] = max(0, S[1] + int(U(-15, 40))); S2[2] = int(U(.3, 1)*t); S2[3] = S2[4] = 0; q, T2 = xy(l2, S2)
            if alive(q, jj + 60): break
        else: no('m2_1'); continue
        e = near(T2, mp); ks = [i for i in range(e + 15, min(len(T2) - 2, e + 110)) if inb(T2[i], 90)]
        if not ks: no('m2_2'); continue
        for _k in range(6):
            i = int(r.choice(ks)); fc = int(r.integers(0, 2)); fp = pin(T2, i, 100, 180, fc)
            if fp is None: continue
            l2['planets'][FB] = dict(p=rd(fp), cls=fc, ab='frb', strong=True, phase=round(U(0, 3), 2)); q, T3 = xy(l2, S2)
            if alive(q, i + 50) and q['frb_n'][0] > 0: break
        else: no('m2_3'); continue
        T2 = T3; e = near(T2, fp); ks = [i for i in range(e + 10, min(len(T2) - 2, e + 120)) if inb(T2[i], 90)]
        if len(ks) < 8: no('m2_4'); continue
        n_ok = 0
        for _k in range(8):
            if n_ok == 2: break
            i = int(r.choice(ks)); cr = shell(r, T2, i, U(160, 300), 'freeze', 240, ang=(20, 70))
            if not inb(cr['p'], 30): continue
            l2['turret'].append(cr); Q = sweep(l2, S2, cr, 240, 2, 4); hit = V_([x['frz_n'][0] > 0 for x in Q])
            if not .1 <= hit.mean() <= .35: l2['turret'].pop(); continue
            c, n = runs(~hit); cr['phase'] = round(4*c/60, 4); n_ok += 1
        if n_ok < 2: no('m2_cr'); continue
        q, T2 = xy(l2, S2)
        if q['frz_n'][0] or not alive(q, i + 30) or idle(l2, 2, 6): no('m2_6'); continue
        i = max(i, gi_(T2, l2))
        if ok(l2): return l2, S2, i
        no('m2_ok')
    return no('m2')
def gi_(T, l):  # 극저온 탄 줄이 길을 건너는 가장 늦은 프레임
    out = 0
    for t in l['turret'][2:]:
        a = V_(t['p']); d = u(t['aim']); rel = T[:, :2] - a; al = rel@d; pe = np.abs(rel@V_([-d[1], d[0]])); k = np.nonzero((pe < 20) & (al > 0) & (al < t['reach']))[0]
        out = max(out, int(k.max()) if len(k) else 0)
    return out
def samples(l, S, n=9600, seed=7, nL=48):
    r = np.random.default_rng(seed); Ls = np.arange(nL)*(PER//nL); m = n//nL; t = int(round(l['fuel']*60)); I = lambda a, b: r.integers(max(0, int(a)), max(1, int(b)), m)
    return Ls, I(S[1]-50, S[1]+70), I(2, t + 1), I(0, 1)*0, I(0, 1)*0  # 본 맵 2 = 출발 + 밀기 하나(124와 같음)
def fl_(X): return [np.repeat(X[0], len(X[1]))] + [np.tile(x, len(X[0])) for x in X[1:]]
def res(l, X, mode=2, key='res', **kw): return go(l, fl_(X), mode, **kw)[key].reshape(len(X[0]), -1)
def z(X, i): X = list(X); X[i] = X[i]*0; return X
def off(l, k, it='ability_off'):
    l = copy.deepcopy(l); (l[k[0]][k[1]])['item'] = it; return l
C_ = 24; GX, GY = W//C_ + 1, H//C_ + 1; CC = np.stack(np.meshgrid((np.arange(GX) + .5)*C_, (np.arange(GY) + .5)*C_, indexing='ij'), -1).reshape(-1, 2)
def tmap(l, X, mode=2):
    q = go(l, fl_(X), mode, trace=True); x = V_([t[0] for t in q['tr']], np.float32)[::3]; y = V_([t[1] for t in q['tr']], np.float32)[::3]; n = x.shape[1]; f = np.arange(len(x))[:, None]*3
    m = (f < np.where(q['res'] > 0, q['fr'], 9999)[None]) & (x > 0) & (x < W) & (y > 0) & (y < H); k, e = np.nonzero(m); B = np.zeros((n, GX, GY), bool); B[e, (x[k, e]//C_).astype(int), (y[k, e]//C_).astype(int)] = True
    D = B.copy(); D[:, 1:] |= B[:, :-1]; D[:, :-1] |= B[:, 1:]; D[:, :, 1:] |= B[:, :, :-1]; D[:, :, :-1] |= B[:, :, 1:]
    return D.reshape(len(X[0]), -1, GX*GY).sum(1)
def goal(l, S, gi, n=3600):  # Goal = 흔든 입력이 모이는 칸 − (답 없음·밀기 하나 뺌·방치·본 맵 1이 지나는 칸)
    l = dict(l); l.pop('G', None); X = samples(l, S, n, 5, 36); m = len(X[1]); A0 = tmap(l, X); A = A0 > 0; den = np.maximum(A.sum(0), 1); Lw = A.mean(0); dens = A0.sum(0)/den/m; v = np.minimum(1, Lw/.25)*np.minimum(1, (dens/.05)**.7)
    q, T = xy(l, S); TT = T[gi + 5:, :2]
    if len(TT) < 5: return 0., (0, 0), None
    dl = np.hypot(CC[:, None, 0] - TT[None, :, 0], CC[:, None, 1] - TT[None, :, 1]).min(1); v = np.where(dl < 50, v, 0)
    for c in range(len(v)):
        if v[c] > 0 and not ok(dict(l, G=CC[c])): v[c] = 0
    if v.max() < .05: return 0., (0, 0), None
    nw = tmap(l, X, 0).sum(0)/np.maximum(A0.sum(0), 1); m1 = tmap(l, X, 1).sum(0)/np.maximum(A0.sum(0), 1); dr = [((tmap(l, z(X, i)) > 0) & A).sum(0)/den for i in (2,)]
    id_ = (tmap(l, [X[0]] + [np.zeros(1, int)]*4) > 0).any(0) | (tmap(l, [X[0]] + [np.zeros(1, int)]*4, 1) > 0).any(0)
    v = v*np.where(id_, .05, 1)*(1 - .9*np.minimum(1, nw*4))*(1 - .9*np.minimum(1, m1*4))
    for d in dr: v = v*(1 - .9*d)
    c = int(np.argmax(v)); return float(v[c]), rd(CC[c]), (round(float(Lw[c]), 2), round(float(dens[c]), 3), [round(float(d[c]), 2) for d in dr], round(float(nw[c]), 2), round(float(m1[c]), 2))
def idle(l, mode, step=4): return int(np.isin(go(l, (np.arange(0, PER, step), 0, 0, 0, 0), mode, 1300)['res'], (1, 17)).sum())
BD = np.arange(-9, 10); KI = [x.ravel() for x in np.meshgrid(range(5), range(19), indexing='ij')]
def bands(l, S, mode=2, code=1):
    k, i = KI; P = np.tile(V_(S, int), (len(k), 1)); d = BD[i]; P[np.arange(len(k)), k] += d; mv = (k == 1) | (k == 2); P[mv, 3] -= d[mv]; bad = (P[:, 1:] < 0).any(1); P[:, 1:] = np.maximum(P[:, 1:], 0); P[:, 0] %= PER
    q = go(l, P.T, mode); out = []
    for h in ((q['res'] == code) & ~bad).reshape(5, 19):
        a = b = 9
        while h[9] and a > 0 and h[a-1]: a -= 1
        while h[9] and b < 18 and h[b+1]: b += 1
        out.append(int(b-a+1) if h[9] else 0)
    return out
def clip(x): return max(0., min(1., x))
def wins(X, w): i, j = np.where(w); return np.stack([X[0][i]] + [x[j] for x in X[1:]], 1)
def pick(l, V, k=16, m=300, **kw):
    sc = V_([(np.abs(V - v) <= (60, 9, 6, 9, 6)).all(1).sum() for v in V[:m]]); B = [(sum(min(x, 10) for x in b) + 4*min(min(b), 9), b, V[q].tolist()) for q in np.argsort(-sc)[:k] for b in [bands(l, V[q].tolist(), **kw)]]; return sorted(B, reverse=True)
CH = [('las', ('turret', 0)), ('gun', ('turret', 1)), ('cr1', ('turret', 2)), ('cr2', ('turret', 3)), ('frb', ('planets', FB))]
def m1tab(l, Ls):
    a_, n_ = [x.ravel() for x in np.meshgrid(np.arange(0, 151, 6), np.arange(2, int(round(l['tf']*60)) + 1, 3))]; q = go(l, fl_((Ls, a_, n_, a_*0, a_*0)), 1); return (q['res'] == 17).reshape(len(Ls), -1), int((q['res'] == 1).sum())
def hard(l):  # 답 없이(본 맵 2 연료)·본 맵 1(tf)로 Goal에 닿는 칸 — 중간 격자(L 6 · A 6 · N 3)
    out = []
    for mode, fu in ((0, l['fuel']), (1, l['tf'])):
        a, n = [x.ravel() for x in np.meshgrid(np.arange(0, 151, 6), np.arange(2, int(round(fu*60)) + 1, 3))]; out.append(int((go(l, fl_((np.arange(0, PER, 6), a, n, a*0, a*0)), mode)['res'] == 1).sum()))
    return out
def score(l, S, cur=0., n=9600):
    X = samples(l, S, n); w = res(l, X) == 1; m = int(w.sum())
    if m < 12: return dict(s=m*1e-6, n=m)
    A = w.any(1); Lw = float(A.mean()); dens = float(m/A.sum()/w.shape[1]); idl = idle(l, 2); nw = int((res(l, X, 0) == 1).sum()); dr = [float(((res(l, z(X, i)) == 1).any(1) & A).sum()/A.sum()) for i in (2,)]
    o = dict(n=m, Lw=round(Lw, 3), dens=round(dens, 4), nw=nw, idle=idl, drop=[round(x, 2) for x in dr]); hd = hard(l); o['hard'] = hd
    s = min(1., (dens/.03)**.7)*clip(Lw/.15)*max(.05, 1 - 5*max(0, Lw - .27))*(.2 if idl else 1)*(1 - .9*min(1, 5*nw/m))/(1 + hd[0]/2)/(1 + hd[1]/2)
    for x in dr: s *= 1 - .85*x
    if s < cur: return dict(o, s=0)
    c, g1 = m1tab(l, X[0]); Lc = float(c.any(1).mean()); c1 = float(c.mean()); i1 = idle(l, 1, 6)
    gl = copy.deepcopy(l); gl['turret'][1]['item'] = 'ability_off'; c0, _ = m1tab(gl, X[0]); lost1 = float((c & ~c0).sum()/max(1, c.sum()))
    o['m1'] = (round(Lc, 2), round(c1, 3), i1, g1, round(lost1, 2)); s *= clip(Lc/.2)*max(.2, 1 - 2*max(0, Lc - .4))*clip(c1/.02)*(1/(1 + i1/5))*(1/(1 + g1))*(.3 + .7*clip(lost1/.3))
    if s < cur: return dict(o, s=0)
    b = pick(l, wins(X, w))[0]; o['band'] = b[1]; o['sol'] = b[2]; T_ = xy(l, b[2])[1]; s *= 1. if T_[:, 1].min() > 20 and T_[:, 1].max() < H - 20 and T_[:, 0].max() < W - 20 else .1; s *= clip((min(b[1]) - 1)/8)*.75 + .25*clip(b[0]/86); o['s'] = s
    if s < cur: return dict(o, s=0)
    ch = {}
    for nm, k in CH:
        w2 = res(off(l, k), X) == 1; lost = float((w & ~w2).sum()/m); new = float((w2 & ~w).sum()/m); ch[nm] = (round(lost, 2), round(new, 2), round(float(w2.any(1).mean()), 2))
        s *= (.15 if nm[:2] == 'cr' else .4) + (.85 if nm[:2] == 'cr' else .6)*clip((lost + .5*new)/.3)
        if s < cur: return dict(o, s=0)
    o['ch'] = ch; o['s'] = s; return o
def mut(l, r, sc):
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 14))
        if k >= 12:  # 극저온 하나를 해법 길의 Goal 앞 자리로 다시 겨눔(기본 해법은 비킴)
            q, T = xy(l, mut.S); G = l.get('G')
            if G is None: continue
            e = near(T, G); ks = [i for i in range(max(5, e - 90), e - 5) if inb(T[i], 60)]
            if not ks: continue
            j = 2 + int(r.integers(0, 2)); cr = shell(r, T, int(r.choice(ks)), r.uniform(150, 280), 'freeze', 240, ang=(20, 70))
            if not inb(cr['p'], 30): continue
            l['turret'][j] = cr; Q = sweep(l, mut.S, cr, 240, 2, 4); hit = V_([x['frz_n'][0] > 0 for x in Q]); c, n = runs(~hit); cr['phase'] = round(4*c/60, 4); continue
        if k < 3: q = l['planets'][k]; q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2))
        elif k < 7:
            q = l['turret'][k - 3]; q['phase'] = round((q['phase'] + N(0, .08*sc)) % (q['period']/60), 4)
            if r.random() < .5: q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2))
            if q['kind'] == 'gun':
                P = l['planets'][LP]['p']; d = dist(q['p'], P); q['aim'] = round(math.degrees(math.atan2(P[1] - q['p'][1], P[0] - q['p'][0])), 2); q['reach'] = round(d - 66, 1)
            else: q['aim'] = round(q['aim'] + N(0, 3*sc), 2)
        elif k == 7: l['O_'] = rd(V_(l['O_']) + N(0, 12*sc, 2))
        elif k == 8: l['vmax'] = float(round(l['vmax'] + N(0, 10*sc))); l['fuel'] = round(float(l['fuel'] + N(0, .03*sc)), 2); l['tf'] = round(float(l['tf'] + N(0, .04*sc)), 2)
        elif k == 9: l['v0'] = rd(V_(l['v0']) + N(0, 4*sc, 2))
        elif k == 10: l['G'] = rd(V_(l['G']) + N(0, 12*sc, 2))
        else: q = l['planets'][FB]; q['phase'] = round((q['phase'] + N(0, .2*sc)) % 3, 2)
    return l
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); K = int(os.environ.get('TOP', 6)); ng = it = 0
    if md == 'gen':
        C = []
        while time.time() - t0 < secs:
            ng += 1; x = gen(r)
            if not x: continue
            l, S, gi = x; it += 1; v, G, info = goal(l, S, gi)
            if v < .01: no('goal'); continue
            l['G'] = G; o = score(l, S); C.append((dict(o, v=round(v, 2), info=info), l, o.get('sol', S))); print(len(C), round(o['s'], 4), {k_: o[k_] for k_ in ('Lw', 'n', 'm1', 'drop', 'nw', 'idle') if k_ in o}, flush=True)
        C.sort(key=lambda o: -o[0]['s']); pool = C[:K]; print('gen', ng, 'built', it, 'scored', len(C), FAIL, round(time.time()-t0))
    else:
        pool = sorted([(score(l, S), l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))[:K]], key=lambda o: -o[0]['s'])[:K]; print([round(o[0]['s'], 4) for o in pool], round(time.time()-t0), flush=True)
        while time.time() - t0 < secs:
            i = int(r.integers(len(pool))); o, l, S = pool[i]; mut.S = S; l2 = mut(l, r, r.choice([.3, 1, 2])); it += 1
            if not ok(l2): continue
            if r.random() < .3: v, G, _ = goal(l2, S, gi_(xy(l2, S)[1], l2)); l2['G'] = G if v > 0 else l2['G']
            o2 = score(l2, S, o['s'])
            if o2['s'] > o['s']: pool[i] = (o2, l2, o2.get('sol', S)); print(it, round(o2['s'], 4), flush=True)
        pool.sort(key=lambda o: -o[0]['s']); print('it', it)
    json.dump(pool, open(f't152d_p_{seed}.json', 'w'))
    for o in pool[:int(os.environ.get('SHOW', 4))]: print(o[0], o[2])
