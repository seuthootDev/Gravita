# T152a Stage 131: 혜성 줄 × 레이저 → 밀기 1 → 연사 줄(셋째 발 뒤) → 행성 M → 정거장 → 밀기 2로 태양풍 띠를 거슬러 → 밀리초 펄서 → Goal.
# S = [L, a1, N1, g, N2]. python t152a_g.py gen|opt <seed> <secs> [in.json ...] → t152a_p_<seed>.json
import sys, json, time, math, copy, os, numpy as np, t152a_fast as F
W, H = 1440, 756; MF = 800; FAIL = {}; PER = 240; V_ = np.array
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=60): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def full(l):  # 혜성 흐름 → 혜성 셋(12초 주기, 4초 간격, 시작·끝 맵 밖)
    l = dict(l); c = l.get('cs')
    if c:
        a = math.radians(c['tilt']); d = np.array([math.sin(a), math.cos(a)])*c['up']; Lh = (H/2 + 172)/math.cos(a); T = 12.0; v = d*2*Lh/T; p = V_([c['x'], H/2]) - d*Lh
        l['comet'] = [dict(p=tuple(np.round(p, 2).tolist()), v=tuple(np.round(v, 3).tolist()), phase=round(c['ph'] + 4*k, 3), period=T, **({'item': c['item']} if c.get('item') else {})) for k in range(3)]
    return l
def go(l, X, maxf=MF, **kw): return F.run(full(l), *X, maxf=maxf, **kw)
def xy(l, S, maxf=MF): q = go(l, S, maxf, trace=True); return q, V_([(a[0][0], a[1][0], a[2][0], a[3][0]) for a in q['tr']])
def side(T, k, off): h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*V_([-math.sin(h), math.cos(h)]), math.degrees(h)
def near(T, c): return int(np.argmin(np.hypot(*(T[:, :2] - c).T)))
def segd(t, p):  # 점 p와 빔 선분 거리
    a = u(t['aim']); r = V_(p) - t['p']; s = float(np.clip(r@a, 0, t['reach'])); return float(np.hypot(*(r - s*a)))
def ok(l):
    P = l['planets'][0]['p']; T = l['turret']; ch = l['charger'][0]; pu = l['pulsar'][0]['p']; w = l['wind'][0]; a = u(w['ang']); b = V_([-a[1], a[0]]); c = V_(w['p']); G = l.get('G')
    cor = [c + i*a*w['size'][0]/2 + j*b*w['size'][1]/2 for i in (-1, 1) for j in (-1, 1)]
    def box(q, m): d = V_(q) - c; return max(abs(d@a) - w['size'][0]/2, abs(d@b) - w['size'][1]/2) > m
    pts = [P, ch, pu] + ([G] if G is not None else []); body = [t['p'] for t in T]
    return inb(P, 60) and inb(ch, 50) and inb(pu, 50) and all(inb(p, 34) for p in body) and all(inb(z, 6) for z in cor) and l['ship'][0] > 70 and inb(l['ship'], 60) \
        and box(P, 62) and box(ch, 30) and box(pu, 34) and all(box(p, 24) for p in body) and dist(P, ch) > 95 and dist(P, pu) > 170 and dist(ch, pu) > 90 \
        and all(dist(p, q) > 62 for p in body for q in pts + [l['ship']]) and dist(body[0], body[1]) > 90 and all(segd(t, P) > 66 and segd(t, ch) > 36 and segd(t, pu) > 36 and segd(t, l['ship']) > 45 for t in T) \
        and segd(T[0], body[1]) > 40 and segd(T[1], body[0]) > 40 and min(segd(T[0], V_(body[1]) + s*u(T[1]['aim'])) for s in range(0, int(T[1]['reach']), 20)) > 50 \
        and .25 <= l['fuel'] <= .8 and 280 <= l['vmax'] <= 460 and l['cs']['x'] - l['ship'][0] > 90 and all(abs(l['cs']['x'] - p[0]) > 60 for p in body) \
        and (G is None or (inb(G, 60) and G[0] > 1000 and dist(G, P) > 110 and dist(G, ch) > 90 and dist(G, pu) > 80 and box(G, 36) and all(segd(t, G) > 45 for t in T)))
def beam(r, T, k, strong):
    U = r.uniform; sg = float(r.choice([-1, 1])); h = math.degrees(math.atan2(T[k, 3], T[k, 2])); aim = h + sg*U(65, 115); back = U(110, 210)
    p = T[k, :2] - back*u(aim); return dict(p=rd(p), kind='laser', aim=round(aim, 1), reach=round(back + U(110, 200)), period=240, phase=round(U(0, 4), 2), **({'strong': True} if strong else {}))
def gen(r):
    U = r.uniform; sg = lambda: float(r.choice([-1, 1]))
    l = dict(ship=rd((U(75, 120), U(160, 600))), v0=rd(U(140, 215)*u(U(-28, 28))), wb=(0, 0, W, H), fuel=round(U(.3, .6), 2), margin=160., vmax=float(round(U(310, 430))), planets=[], turret=[], charger=[], pulsar=[], wind=[]); t = l['fuel']*60
    S = [int(U(0, 240)), int(U(8, 80)), int(U(.6, 1)*t), 0, 0]; l['cs'] = dict(x=round(U(205, 290), 1), tilt=round(U(-14, 14), 1), up=int(sg()), ph=round(U(0, 4), 2))
    q, T = xy(dict(l, cs=None), S)
    def at(a, b, m=80):
        k = [k for k in range(5, len(T)-2) if a < T[k, 0] < b and inb(T[k], m)]; return int(r.choice(k)) if k else None
    k1, k2 = at(330, 440), at(520, 680)
    if k1 is None or k2 is None: return no('beam')
    l['turret'] = [beam(r, T, k1, False), beam(r, T, k2, True)]
    k = at(700, 860)
    if k is None: return no('pl')
    p, h = side(T, k, sg()*U(95, 170)); l['planets'].append(dict(p=rd(p), cls=1))
    if not inb(p, 60): return no('plb')
    q, T = xy(dict(l, cs=None, turret=[]), S); e = near(T, p); ks = [k for k in range(e + 18, len(T)-2) if inb(T[k], 70) and T[k, 0] > 850]
    if not ks: return no('ch')
    k = ks[min(len(ks)-1, int(U(0, 45)))]; l['charger'] = [rd(side(T, k, U(-14, 14))[0])]; b0 = S[1] + S[2]
    for _ in range(12):
        l2 = copy.deepcopy(l); S2 = list(S); S2[3] = max(3, k + int(U(-10, 50)) - b0); S2[4] = int(U(.35, .9)*t); q, T = xy(dict(l2, cs=None, turret=[]), S2); ks = [j for j in range(k + 14, len(T)-2) if inb(T[j], 90) and T[j, 0] > 950]
        if not ks: continue
        j = ks[min(len(ks)-1, int(U(0, 60)))]; h = math.degrees(math.atan2(T[j, 3], T[j, 2])); l2['wind'] = [dict(p=rd(T[j, :2]), size=(round(U(110, 210)), round(U(100, 170))), ang=round(h + 180 + sg()*U(0, 45), 1), acc=120.0, strong=True)]
        q, T = xy(dict(l2, cs=None, turret=[]), S2); ks = [i for i in range(j + 25, len(T)-2) if inb(T[i], 60) and T[i, 0] > 1000]
        if not ks: continue
        i = int(r.choice(ks)); p, _ = side(T, i, sg()*U(45, 130)); l2['pulsar'] = [dict(p=rd(p), on=1.0, off=1.0, phase=round(U(0, 1), 2), strong=True)]
        if ok(l2): return l2, S2
    return no('wind')
def samples(l, S, n=9600, seed=7, nL=40):
    r = np.random.default_rng(seed); Ls = np.arange(nL)*PER//nL; m = n//nL; t = int(round(l['fuel']*60)); I = lambda a, b: r.integers(max(0, int(a)), max(1, int(b)), m); h = m//2
    return Ls, np.r_[I(S[1]-50, S[1]+60)[:h], I(0, 170)[h:]], I(3, t + 1), np.r_[I(S[3]-60, S[3]+70)[:h], I(0, 260)[h:]], I(3, t + 1)
def fl_(X): return [np.repeat(X[0], len(X[1]))] + [np.tile(x, len(X[0])) for x in X[1:]]
def res(l, X, key='res', **kw): return go(l, fl_(X), **kw)[key].reshape(len(X[0]), -1)
def z(X, i): X = list(X); X[i] = X[i]*0; return X
def off(l, k, it='ability_off'):
    l = copy.deepcopy(l); (l['cs'] if k == 'cs' else l[k[0]][k[1]])['item'] = it; return l
def rm(l, k):
    l = copy.deepcopy(l)
    if k == 'cs': l.pop('cs')
    else: l[k[0]].pop(k[1])
    return l
VAR = [('rapid', ('turret', 1)), ('solar', ('wind', 0)), ('ms', ('pulsar', 0)), ('comet', 'cs')]
REM = [('laser-', ('turret', 0)), ('rapid-', ('turret', 1)), ('comet-', 'cs'), ('ms-', ('pulsar', 0)), ('M-', ('planets', 0)), ('solar-', ('wind', 0))]
C_ = 24; GX, GY = W//C_ + 1, H//C_ + 1; CC = np.stack(np.meshgrid((np.arange(GX) + .5)*C_, (np.arange(GY) + .5)*C_, indexing='ij'), -1).reshape(-1, 2)
def tmap(l, X, **kw):
    q = go(l, fl_(X), trace=True, **kw); x = V_([t[0] for t in q['tr']], np.float32)[::3]; y = V_([t[1] for t in q['tr']], np.float32)[::3]; n = x.shape[1]; f = np.arange(len(x))[:, None]*3
    m = (f < np.where(q['res'] > 0, q['fr'], 9999)[None]) & (x > 0) & (x < W) & (y > 0) & (y < H); k, e = np.nonzero(m); B = np.zeros((n, GX, GY), bool); B[e, (x[k, e]//C_).astype(int), (y[k, e]//C_).astype(int)] = True
    D = B.copy(); D[:, 1:] |= B[:, :-1]; D[:, :-1] |= B[:, 1:]; D[:, :, 1:] |= B[:, :, :-1]; D[:, :, :-1] |= B[:, :, 1:]
    return D.reshape(len(X[0]), -1, GX*GY).sum(1)
def goal(l, S, n=3600):
    l = dict(l); l.pop('G', None); X = samples(l, S, n, 5, 30); m = len(X[1]); A0 = tmap(l, X); A = A0 > 0; den = np.maximum(A.sum(0), 1); T0 = np.maximum(A0.sum(0), 1); Lw = A.mean(0); dens = A0.sum(0)/den/m; v = np.minimum(1, Lw/.2)*np.minimum(1, (dens/.05)**.7)
    for c in np.nonzero(v > 0)[0]:
        if not ok(dict(l, G=CC[c])): v[c] = 0
    if v.max() < .08: return 0., (0, 0), None
    dr = [tmap(l, z(X, 2)).sum(0)/T0, tmap(l, z(X, 4)).sum(0)/T0, tmap(l, X, charger_on=False).sum(0)/T0]
    id_ = tmap(l, [X[0]] + [np.zeros(1, int)]*4).sum(0) > 0
    v = v*np.where(id_, .05, 1)
    for d in dr: v = v*(1 - .95*np.minimum(1, 2*d))
    c = int(np.argmax(v)); return float(v[c]), rd(CC[c]), (round(float(Lw[c]), 2), round(float(dens[c]), 3), [round(float(d[c]), 2) for d in dr])
def idle(l, step=1): return int((go(l, (np.arange(0, PER, step), 0, 0, 0, 0), 1300)['res'] == 1).sum())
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
    t = int(round(l['fuel']*60)); a = np.arange(0, 260, 4); return float((res(l, [np.arange(0, PER, 8), a, a*0 + 2*t, a*0, a*0]) == 1).any(1).mean())
def after(l, V, k=1):  # 연사 줄을 셋째 발 뒤 ~ 다음 첫 발 전에 건넌 비율, 셋째 발 직후(나이 160~214) 비율
    t = l['turret'][k]; a = u(t['aim']); q = go(l, V.T, 400, trace=True); x = V_([z_[0] for z_ in q['tr']]) - t['p'][0]; y = V_([z_[1] for z_ in q['tr']]) - t['p'][1]; s = -x*a[1] + y*a[0]; hit = s[1:]*s[:-1] <= 0
    g_ = (hit.argmax(0) + V[:, 0] + int(round(t['phase']*60))) % 240; return float(((g_ >= 160) | (g_ < 60)).mean()), float(((g_ >= 160) & (g_ < 215)).mean())
def score(l, S, cur=0., n=9600):
    X = samples(l, S, n); q = go(l, fl_(X)); w = (q['res'] == 1).reshape(len(X[0]), -1); m = int(w.sum())
    if m < 12: return dict(s=m*1e-6, n=m)
    A = w.any(1); Lw = float(A.mean()); dens = float(m/A.sum()/w.shape[1]); s = min(1., (dens/.03)**.7)*clip(Lw/.18)*max(.05, 1 - 6*max(0, Lw - .25)); o = dict(n=m, Lw=round(Lw, 3), dens=round(dens, 4))
    if s < cur: return dict(o, s=0)
    r_ = np.random.default_rng(3); I = lambda a, b: r_.integers(a, b, 320); t = int(round(l['fuel']*60)); Y = [np.arange(4, PER, 8), I(0, 180), I(3, t + 1), I(0, 280), I(3, t + 1)]; m_ = max(20, int((res(l, Y) == 1).sum()))
    dr = [float((res(l, z(Y, i)) == 1).sum()/m_) for i in (2, 4)] + [float((res(l, Y, charger_on=False) == 1).sum()/m_)]; o['drop'] = [m_] + [round(x, 3) for x in dr]  # 넓은 표본: 우회로까지 봄
    for x in dr: s *= 1 - .9*min(1, 7*x)
    if s < cur: return dict(o, s=0)
    aft, late = after(l, wins(X, w)); o['aft'] = (round(aft, 2), round(late, 2)); s *= (.3 + .7*clip(aft/.8))*(.7 + .3*clip(late/.4))
    if s < cur: return dict(o, s=0)
    il = idle(l); h = hold(l); o['idle'] = il; o['hold'] = round(h, 2); s *= (.2 if il else 1)*(1 - .8*min(1, 6*h))
    if s < cur: return dict(o, s=0)
    us = q['used'].reshape(w.shape); w2 = w & (us <= .9)
    if w2.sum() < 8: s *= .4; w2 = w
    b = pick(l, wins(X, w2))[0]; o['band'] = b[1]; o['sol'] = b[2]; T_ = xy(l, b[2])[1]; s *= 1. if T_[:, 1].min() > 20 and T_[:, 1].max() < H - 20 and T_[:, 0].max() < W - 20 else .1; s *= clip((min(b[1])-1)/8)*.75 + .25*clip(b[0]/100); o['s'] = s
    if s < cur: return dict(o, s=0)
    ch = {}
    for nm, k in VAR + REM[:4]:
        w3 = res(rm(l, k) if nm[-1] == '-' else off(l, k), X) == 1; lost = float((w & ~w3).sum()/m); new = float((w3 & ~w).sum()/m); ch[nm] = (round(lost, 2), round(new, 2), round(float(w3.any(1).mean()), 2)); g = clip((lost + new)/.35)
        s *= (.15 + .85*g) if nm == 'rapid' else .35 + .65*g if nm in ('solar', 'ms') else .3 + .7*clip((lost + new)/.25) if nm == 'laser-' else .6 + .4*g
        if s < cur: return dict(o, s=0)
    r_ = max(ch['rapid'][2], ch['comet'][2])/Lw; s *= .7 + .3*clip((r_ - 1)/.25); o['ch'] = ch; bad = 0
    for k in (('planets', 0), ('pulsar', 0)):
        for it in ('gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert'): bad += idle(off(l, k, it), 2) > 0
    for _, k in VAR + [('laser', ('turret', 0))]: bad += idle(off(l, k), 2) > 0
    o['ibad'] = int(bad); s *= .85**bad; o['s'] = s; return o
def mut(l, r, sc):
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 14))
        if k < 2: q = l['planets'][0]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2))
        elif k == 2: l['charger'][0] = rd(V_(l['charger'][0]) + N(0, 10*sc, 2))
        elif k in (3, 4): q = l['pulsar'][0]; q['p'] = rd(V_(q['p']) + N(0, 12*sc, 2)); q['phase'] = round((q['phase'] + N(0, .15*sc)) % 1, 2)
        elif k in (5, 6): q = l['wind'][0]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2)); q['ang'] = round(q['ang'] + N(0, 8*sc), 1); q['size'] = [round(float(np.clip(q['size'][0] + N(0, 12*sc), 90, 260))), round(float(np.clip(q['size'][1] + N(0, 10*sc), 90, 190)))]
        elif k in (7, 8): q = l['turret'][int(r.integers(0, 2))]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2)); q['aim'] = round(q['aim'] + N(0, 5*sc), 1); q['reach'] = round(float(np.clip(q['reach'] + N(0, 15*sc), 180, 460)))
        elif k in (9, 10): q = l['turret'][int(r.integers(0, 2))]; q['phase'] = round((q['phase'] + N(0, .35*sc)) % 4, 2)
        elif k == 11: l['vmax'] = float(round(l['vmax'] + N(0, 12*sc))); l['fuel'] = round(float(l['fuel'] + N(0, .04*sc)), 2)
        elif k == 12: q = l['cs']; q['x'] = round(q['x'] + N(0, 10*sc), 1); q['ph'] = round((q['ph'] + N(0, .3*sc)) % 4, 2); l['v0'] = rd(V_(l['v0']) + N(0, 4*sc, 2))
        else: l['G'] = rd(V_(l['G']) + N(0, 14*sc, 2))
    return l
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); K = int(os.environ.get('TOP', 6)); ng = it = 0
    if md == 'gen':
        C = []
        while time.time() - t0 < secs:
            ng += 1; x = gen(r)
            if not x: continue
            l, S = x; it += 1; v, G, info = goal(l, S)
            if v < .1: no('goal'); continue
            l['G'] = G; o = score(l, S); C.append((dict(o, v=round(v, 2), info=info), l, o.get('sol', S)))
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
    json.dump(pool, open(f't152a_p_{seed}.json', 'w'))
    for o in pool[:int(os.environ.get('SHOW', 4))]: print(o[0], o[2])
