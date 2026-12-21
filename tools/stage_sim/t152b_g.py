# T152b Stage 132: 소행성 줄 × 역중력건 박자 출발 → 밀기 1(행성 L 스치는 거리) → 뒤집힌 L이 밀어 올림 → 가속 반사판 → 행성 M(원본 중력건 ×0.5) → 캐링턴 드는 때 밀기 2 → Goal.
# S = [L, a1, N1, g, N2]. python t152b_g.py gen|opt <seed> <secs> [in.json ...] → t152b_p_<seed>.json
import sys, json, time, math, copy, os, numpy as np, t152b_fast as F
W, H = 1600, 756; MF = 900; FAIL = {}; PER = 360; V_ = np.array
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=60): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def full(l):  # 소행성 흐름 → 소행성 셋(18초 주기, 6초 간격 = 360f 박자, 시작·끝 맵 밖)
    l = dict(l); c = l.get('as')
    if c:
        a = math.radians(c['tilt']); d = np.array([math.sin(a), math.cos(a)])*c['up']; Lh = (H/2 + 172)/math.cos(a); T = 18.0; v = d*2*Lh/T; p = V_([c['x'], H/2]) - d*Lh
        l['ast'] = [dict(p=tuple(np.round(p, 2).tolist()), v=tuple(np.round(v, 3).tolist()), phase=round(c['ph'] + 6*k, 3), period=T) for k in range(3)]
    return l
def go(l, X, maxf=MF, **kw): return F.run(full(l), *X, maxf=maxf, **kw)
def xy(l, S, maxf=MF): q = go(l, S, maxf, trace=True); return q, V_([(a[0][0], a[1][0], a[2][0], a[3][0]) for a in q['tr']])
def side(T, k, off): h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*V_([-math.sin(h), math.cos(h)]), math.degrees(h)
def near(T, c): return int(np.argmin(np.hypot(*(T[:, :2] - c).T)))
def gun(r, P, tgt, strong, avoid):  # 목표 행성을 겨누는 중력건, 길(avoid 점들)에서 떨어진 자리
    for _ in range(30):
        d = r.uniform(140, 230); a = r.uniform(0, 360); p = V_(P) + d*u(a)
        if inb(p, 40) and min(np.hypot(*(avoid - p).T)) > 80:
            aim = math.degrees(math.atan2(P[1] - p[1], P[0] - p[0])); return dict(kind='gun', p=rd(p), aim=round(aim, 2), reach=round(d - 66, 1), period=PER, phase=round(r.uniform(0, 6), 3), target=tgt, up=False, **({'strong': True} if strong else {}))
def ok(l):
    Pl, Pm = l['planets'][0]['p'], l['planets'][1]['p']; T = l['turret']; rf = l['refl'][0]; ge = l['geo'][0]; G = l.get('G')
    body = [t['p'] for t in T]; pts = [Pl, Pm, ge['p']]
    return inb(Pl, 75) and inb(Pm, 65) and inb(ge['p'], ge['r'] + 5) and inb(rf['p'], 50) and all(inb(p, 30) for p in body) and dist(Pl, Pm) > 260 \
        and all(dist(p, q) > 90 for p in body for q in [Pl, Pm, rf['p'], l['ship']]) and dist(body[0], body[1]) > 80 and dist(rf['p'], Pl) > 120 and dist(rf['p'], Pm) > 100 \
        and dist(ge['p'], Pm) > ge['r'] + 70 and dist(ge['p'], Pl) > ge['r'] + 90 and dist(ge['p'], rf['p']) > ge['r'] + 40 and all(dist(ge['p'], p) > ge['r'] + 30 for p in body) \
        and .25 <= l['fuel'] <= .8 and 300 <= l['vmax'] <= 480 and l['as']['x'] - l['ship'][0] > 90 and abs(l['as']['x'] - Pl[0]) > 140 and all(abs(l['as']['x'] - p[0]) > 50 for p in body) \
        and (G is None or (inb(G, 60) and G[0] > 950 and dist(G, Pm) > 100 and dist(G, Pl) > 140 and dist(G, rf['p']) > 70 and all(dist(G, p) > 70 for p in body)))
def gen(r):
    U = r.uniform; sg = lambda: float(r.choice([-1, 1]))
    l = dict(ship=rd((U(80, 120), U(200, 560))), v0=rd(U(140, 210)*u(U(-25, 25))), wb=(0, 0, W, H), fuel=round(U(.3, .6), 2), margin=160., vmax=float(round(U(330, 460))), planets=[], turret=[], refl=[], geo=[]); t = l['fuel']*60
    S = [int(U(0, PER)), int(U(5, 60)), int(U(.5, 1)*t), 0, 0]; l['as'] = dict(x=round(U(200, 300), 1), tilt=round(U(-14, 14), 1), up=int(sg()), ph=round(U(0, 6), 2))
    def at(T, a, b, m=80, k0=5):
        k = [k for k in range(k0, len(T)-2) if a < T[k, 0] < b and inb(T[k], m)]; return int(r.choice(k)) if k else None
    q, T = xy(dict(l, **{'as': None}), S); k = at(T, 430, 660, 110)
    if k is None: return no('L')
    p, _ = side(T, k, sg()*U(95, 165)); l['planets'].append(dict(p=rd(p), cls=2))
    if not inb(p, 75): return no('Lb')
    g = gun(r, p, 0, True, T[:, :2])
    if g is None: return no('gun')
    l['turret'].append(g); q, T = xy(dict(l, **{'as': None}), S)
    if q['res'][0] in (2, 3, 6): return no('Lcrash')
    k = at(T, 720, 960, 90)
    if k is None: return no('refl')
    h = math.degrees(math.atan2(T[k, 3], T[k, 2])); l['refl'] = [dict(p=rd(T[k, :2]), ang=round(math.radians(h + 90 + sg()*U(15, 40)), 4), len=round(U(80, 130), 1), boost=True)]
    q, T = xy(dict(l, **{'as': None}), S); k = at(T, 900, 1200, 90, k + 6)
    if k is None: return no('M')
    p, _ = side(T, k, sg()*U(80, 150)); l['planets'].append(dict(p=rd(p), cls=1))
    if not inb(p, 65): return no('Mb')
    g = gun(r, p, 1, False, T[:, :2])
    if g is None: return no('gun2')
    l['turret'].append(g); q, T = xy(dict(l, **{'as': None}), S); b0 = S[1] + S[2]
    k = at(T, 1050, 1420, 100, k + 10)
    if k is None: return no('geo')
    l['geo'] = [dict(p=rd(T[k, :2] + U(-25, 25, 2)), r=round(U(60, 90), 1), flip=3.0, phase=round(U(0, 3), 3), strong=True)]
    S2 = list(S); S2[3] = max(3, k - b0 + int(U(-15, 10))); S2[4] = int(U(.3, .9)*t); a2 = b0 + S2[3]
    q, T = xy(dict(l, **{'as': None}), S2); _, T0 = xy(dict(l, **{'as': None}), S2[:4] + [0]); e = a2 + S2[4]
    js = [j for j in range(e + 25, min(len(T) - 2, e + 240)) if inb(T[j], 65) and T[j, 0] > 950 and (j >= len(T0) or np.hypot(*(T0[:, :2] - T[j, :2]).T).min() > 95)]
    if not js: return no('G')
    l['G'] = rd(T[int(r.choice(js)), :2])
    return (l, S2) if ok(l) else no('ok')
def samples(l, S, n=9600, seed=7, nL=48):
    r = np.random.default_rng(seed); Ls = np.arange(nL)*PER//nL; m = n//nL; t = int(round(l['fuel']*60)); I = lambda a, b: r.integers(max(0, int(a)), max(1, int(b)), m); h = m//2
    return Ls, np.r_[I(S[1]-50, S[1]+60)[:h], I(0, 170)[h:]], I(3, t + 1), np.r_[I(S[3]-60, S[3]+70)[:h], I(0, 320)[h:]], I(3, t + 1)
def fl_(X): return [np.repeat(X[0], len(X[1]))] + [np.tile(x, len(X[0])) for x in X[1:]]
def res(l, X, key='res', **kw): return go(l, fl_(X), **kw)[key].reshape(len(X[0]), -1)
def z(X, i): X = list(X); X[i] = X[i]*0; return X
def off(l, k, it='ability_off'):
    l = copy.deepcopy(l); l[k[0]][k[1]]['item'] = it; return l
def rm(l, k):
    l = copy.deepcopy(l)
    if k == 'as': l.pop('as')
    else:
        l[k[0]].pop(k[1])
        if k[0] == 'planets': l['turret'] = [t for t in l['turret'] if t['target'] != k[1]]  # 목표를 잃은 중력건도 뺌
    return l
VAR = [('rev', ('turret', 0)), ('gun', ('turret', 1)), ('carr', ('geo', 0)), ('boost', ('refl', 0))]
REM = [('rev-', ('turret', 0)), ('as-', 'as'), ('M-', ('planets', 1)), ('refl-', ('refl', 0))]
C_ = 24; GX, GY = W//C_ + 1, H//C_ + 1; CC = np.stack(np.meshgrid((np.arange(GX) + .5)*C_, (np.arange(GY) + .5)*C_, indexing='ij'), -1).reshape(-1, 2)
def tmap(l, X, **kw):
    q = go(l, fl_(X), trace=True, **kw); x = V_([t[0] for t in q['tr']], np.float32)[::3]; y = V_([t[1] for t in q['tr']], np.float32)[::3]; n = x.shape[1]; f = np.arange(len(x))[:, None]*3
    m = (f < np.where(q['res'] > 0, q['fr'], 9999)[None]) & (x > 0) & (x < W) & (y > 0) & (y < H); k, e = np.nonzero(m); B = np.zeros((n, GX, GY), bool); B[e, (x[k, e]//C_).astype(int), (y[k, e]//C_).astype(int)] = True
    D = B.copy(); D[:, 1:] |= B[:, :-1]; D[:, :-1] |= B[:, 1:]; D[:, :, 1:] |= B[:, :, :-1]; D[:, :, :-1] |= B[:, :, 1:]
    return D.reshape(len(X[0]), -1, GX*GY).sum(1)
def goal(l, S, n=3600):
    l = dict(l); l.pop('G', None); X = samples(l, S, n, 5, 36); m = len(X[1]); A0 = tmap(l, X); A = A0 > 0; den = np.maximum(A.sum(0), 1); T0 = np.maximum(A0.sum(0), 1); Lw = A.mean(0); dens = A0.sum(0)/den/m; v = np.minimum(1, Lw/.2)*np.minimum(1, (dens/.05)**.7)
    for c in np.nonzero(v > 0)[0]:
        if not ok(dict(l, G=CC[c])): v[c] = 0
    if v.max() < .08: return 0., (0, 0), None
    dr = [tmap(l, z(X, 2)).sum(0)/T0, tmap(l, z(X, 4)).sum(0)/T0, tmap(rm(l, ('turret', 0)), X).sum(0)/T0]
    id_ = tmap(l, [X[0]] + [np.zeros(1, int)]*4).sum(0) > 0
    v = v*np.where(id_, .05, 1)
    for d in dr: v = v*(1 - .95*np.minimum(1, 2*d))
    c = int(np.argmax(v)); return float(v[c]), rd(CC[c]), (round(float(Lw[c]), 2), round(float(dens[c]), 3), [round(float(d[c]), 2) for d in dr])
def idle(l, step=1): return int((go(l, (np.arange(0, PER, step), 0, 0, 0, 0), 1400)['res'] == 1).sum())
BD = np.arange(-9, 10); KI = [x.ravel() for x in np.meshgrid(range(5), range(19), indexing='ij')]
def bands(l, S, got=False):  # 뒤 조작은 절대 프레임 고정(robust와 같게), L을 바꾸면 전체가 옮겨짐
    k, i = KI; P = np.tile(V_(S, int), (len(k), 1)); d = BD[i]; P[np.arange(len(k)), k] += d; mv = (k == 1) | (k == 2); P[mv, 3] -= d[mv]; bad = (P[:, 1:] < 0).any(1); P[:, 1:] = np.maximum(P[:, 1:], 0); P[:, 0] %= PER
    q = go(l, P.T); out = []
    for h in ((q['res'] == 1) & (q['got'] if got else True) & ~bad).reshape(5, 19):
        a = b = 9
        while h[9] and a > 0 and h[a-1]: a -= 1
        while h[9] and b < 18 and h[b+1]: b += 1
        out.append(int(b-a+1) if h[9] else 0)
    return out
def clip(x): return max(0., min(1., x))
def wins(X, w): i, j = np.where(w); return np.stack([X[0][i]] + [x[j] for x in X[1:]], 1)
def pick(l, V, k=20, m=300, **kw):
    if len(V) > m: V = V[np.random.default_rng(3).permutation(len(V))]
    sc = V_([(np.abs(V - v) <= (8, 9, 6, 9, 6)).all(1).sum() for v in V[:m]]); B = [(sum(min(x, 12) for x in b) + 4*min(min(b), 10), b, V[q].tolist()) for q in np.argsort(-sc)[:k] for b in [bands(l, V[q].tolist(), **kw)]]; return sorted(B, reverse=True)
def hold(l):
    t = int(round(l['fuel']*60)); a = np.arange(0, 300, 4); return float((res(l, [np.arange(0, PER, 8), a, a*0 + 2*t, a*0, a*0]) == 1).any(1).mean())
def inside(l, V, m=300):  # 이긴 입력 중 밀기 2를 캐링턴 안(r + 20)에서 시작한 비율, 밀기 1을 행성 L 앞(x < L.x)에서 끝낸 비율
    if len(V) > m: V = V[np.random.default_rng(4).permutation(len(V))[:m]]
    q = go(l, V.T, trace=True); x = V_([t[0] for t in q['tr']]); y = V_([t[1] for t in q['tr']]); i = np.arange(len(V)); a2 = np.minimum(V[:, 1] + V[:, 2] + V[:, 3], len(x) - 1); b1 = np.minimum(V[:, 1] + V[:, 2], len(x) - 1)
    e = l['geo'][0]; c = np.hypot(x[a2, i] - e['p'][0], y[a2, i] - e['p'][1]) < e['r'] + 20; return float(c.mean()), float((x[b1, i] < l['planets'][0]['p'][0]).mean())
def score(l, S, cur=0., n=9600):
    X = samples(l, S, n); q = go(l, fl_(X)); w = (q['res'] == 1).reshape(len(X[0]), -1); m = int(w.sum())
    if m < 12: return dict(s=m*1e-6, n=m)
    A = w.any(1); Lw = float(A.mean()); dens = float(m/A.sum()/w.shape[1]); s = min(1., (dens/.03)**.7)*clip(Lw/.15)*max(.05, 1 - 6*max(0, Lw - .27)); o = dict(n=m, Lw=round(Lw, 3), dens=round(dens, 4))
    if s < cur: return dict(o, s=0)
    r_ = np.random.default_rng(3); I = lambda a, b: r_.integers(a, b, 320); t = int(round(l['fuel']*60)); Y = [np.arange(4, PER, 8), I(0, 180), I(3, t + 1), I(0, 320), I(3, t + 1)]; m_ = max(20, int((res(l, Y) == 1).sum()))
    dr = [float((res(l, z(Y, i)) == 1).sum()/m_) for i in (2, 4)]; o['drop'] = [m_] + [round(x, 3) for x in dr]  # 넓은 표본: 우회로까지 봄
    for x in dr: s *= max(.03, 1 - 2.5*x)**2
    if s < cur: return dict(o, s=0)
    ins, pre = inside(l, wins(X, w)); o['in'] = (round(ins, 2), round(pre, 2)); s *= (.6 + .4*clip(ins/.8))*(.5 + .5*clip(pre/.8))
    if s < cur: return dict(o, s=0)
    il = idle(l); h = hold(l); o['idle'] = il; o['hold'] = round(h, 2); s *= (.2 if il else 1)*max(.03, 1 - 3.5*h)
    if s < cur: return dict(o, s=0)
    us = q['used'].reshape(w.shape); w2 = w & (us <= .9)
    if w2.sum() < 8: s *= .4; w2 = w
    b = pick(l, wins(X, w2))[0]; o['band'] = b[1]; o['sol'] = b[2]; T_ = xy(l, b[2])[1]; s *= 1. if T_[:, 1].min() > 20 and T_[:, 1].max() < H - 20 and T_[:, 0].max() < W - 20 else .1; s *= clip((min(b[1])-2)/7)**1.5*.85 + .15*clip(b[0]/100); o['s'] = s
    if s < cur: return dict(o, s=0)
    ch = {}
    for nm, k in VAR + REM:
        w3 = res(rm(l, k) if nm[-1] == '-' else off(l, k), X) == 1; lost = float((w & ~w3).sum()/m); new = float((w3 & ~w).sum()/m); ch[nm] = (round(lost, 2), round(new, 2), round(float(w3.any(1).mean()), 2)); g = clip((lost + new)/.35)
        s *= (.1 + .9*clip((lost + new)/.6)) if nm in ('rev', 'rev-') else .35 + .65*g if nm in ('carr', 'boost', 'M-', 'as-') else .6 + .4*g
        if s < cur: return dict(o, s=0)
    r2 = max(ch['gun'][2], ch['carr'][2])/Lw; s *= .7 + .3*clip((r2 - 1)/.25); o['ch'] = ch; bad = 0
    for k in (('planets', 0), ('planets', 1)):
        for it in ('gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert'): bad += idle(off(l, k, it), 2) > 0
    for _, k in VAR: bad += idle(off(l, k), 2) > 0
    o['ibad'] = int(bad); s *= .85**bad; o['s'] = s; return o
def mut(l, r, sc):
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 14))
        if k < 2: q = l['planets'][k]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2))
        elif k == 2: q = l['refl'][0]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2)); q['ang'] = round(q['ang'] + N(0, .1*sc), 4); q['len'] = round(float(np.clip(q['len'] + N(0, 8*sc), 70, 150)), 1)
        elif k in (3, 4): q = l['geo'][0]; q['p'] = rd(V_(q['p']) + N(0, 12*sc, 2)); q['phase'] = round((q['phase'] + N(0, .2*sc)) % 3, 3); q['r'] = round(float(np.clip(q['r'] + N(0, 6*sc), 50, 100)), 1)
        elif k in (5, 6, 7, 8):
            q = l['turret'][k % 2]; P = l['planets'][q['target']]['p']
            if k < 7: q['phase'] = round((q['phase'] + N(0, .4*sc)) % 6, 3)
            else:
                p = V_(q['p']) + N(0, 10*sc, 2); d = dist(p, P); q['p'] = rd(p); q['aim'] = round(math.degrees(math.atan2(P[1] - p[1], P[0] - p[0])), 2); q['reach'] = round(d - 66, 1)
        elif k == 11: l['vmax'] = float(round(l['vmax'] + N(0, 12*sc))); l['fuel'] = round(float(l['fuel'] + N(0, .04*sc)), 2)
        elif k in (9, 10, 12): q = l['as']; q['x'] = round(q['x'] + N(0, 10*sc), 1); q['ph'] = round((q['ph'] + N(0, .4*sc)) % 6, 2); l['v0'] = rd(V_(l['v0']) + N(0, 4*sc, 2))
        else: l['G'] = rd(V_(l['G']) + N(0, 14*sc, 2))
    for q in l['turret']:  # 목표를 따라 다시 겨눔
        P = l['planets'][q['target']]['p']; q['aim'] = round(math.degrees(math.atan2(P[1] - q['p'][1], P[0] - q['p'][0])), 2); q['reach'] = round(dist(q['p'], P) - 66, 1)
    return l
def regoal(r, l, S):  # 앞 구조(행성 L·반사판·행성 M)는 두고 캐링턴·밀기 2·Goal만 다시 놓음
    U = r.uniform; l = copy.deepcopy(l); l.pop('G', None); t = l['fuel']*60; S = list(S); S[3] = 600; S[4] = 0; b0 = S[1] + S[2]
    q, T = xy(dict(l, geo=[], **{'as': None}), S); kM = near(T, V_(l['planets'][1]['p']))
    k = [k for k in range(kM - 20, len(T) - 2) if inb(T[k], 100) and T[k, 0] > 900]
    if not k: return no('rgeo')
    k = int(r.choice(k)); l['geo'] = [dict(p=rd(T[k, :2] + U(-25, 25, 2)), r=round(U(60, 90), 1), flip=3.0, phase=round(U(0, 3), 3), strong=True)]
    S[3] = max(3, k - b0 + int(U(-15, 10))); S[4] = int(U(.3, .9)*t); a2 = b0 + S[3]; e = a2 + S[4]
    q, T = xy(dict(l, **{'as': None}), S); _, T0 = xy(dict(l, **{'as': None}), S[:4] + [0])
    js = [j for j in range(e + 25, min(len(T) - 2, e + 240)) if inb(T[j], 65) and T[j, 0] > 950 and (j >= len(T0) or np.hypot(*(T0[:, :2] - T[j, :2]).T).min() > 95)]
    if not js: return no('rG')
    l['G'] = rd(T[int(r.choice(js)), :2]); return (l, S) if ok(l) else no('rok')
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); K = int(os.environ.get('TOP', 6)); ng = it = 0
    if md == 'reg':
        src = [(l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))[:K]]; C = []
        while time.time() - t0 < secs:
            ng += 1; l, S = src[ng % len(src)]; x = regoal(r, l, S)
            if not x: continue
            it += 1; v, info = 1., None; o = score(x[0], x[1]); C.append((o, x[0], o.get('sol', x[1])))
        C.sort(key=lambda o: -o[0]['s']); pool = C[:K]; print('reg', ng, 'scored', it, FAIL, round(time.time()-t0))
    elif md == 'gen':
        C = []
        while time.time() - t0 < secs:
            ng += 1; x = gen(r)
            if not x: continue
            l, S = x; it += 1; v, info = 1., None
            o = score(l, S); C.append((dict(o, v=round(v, 2), info=info), l, o.get('sol', S)))
        C.sort(key=lambda o: -o[0]['s']); pool = C[:K]; print('gen', ng, 'built', it, 'scored', len(C), FAIL, round(time.time()-t0))
    else:
        pool = sorted([(score(l, S), l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))[:K]], key=lambda o: -o[0]['s'])[:K]; print([round(o[0]['s'], 4) for o in pool], round(time.time()-t0), flush=True)
        while time.time() - t0 < secs:
            i = int(r.integers(len(pool))); o, l, S = pool[i]; l2 = mut(l, r, r.choice([.3, 1, 2])); it += 1
            if not ok(l2): continue
            if r.random() < .12: v, G, _ = goal(l2, S); l2['G'] = G if v > 0 else l2['G']
            o2 = score(l2, S, o['s'])
            if o2['s'] > o['s']: pool[i] = (o2, l2, o2.get('sol', S))
        pool.sort(key=lambda o: -o[0]['s']); print('it', it)
    json.dump(pool, open(f't152b_p_{seed}.json', 'w'))
    for o in pool[:int(os.environ.get('SHOW', 4))]: print(o[0], o[2])
