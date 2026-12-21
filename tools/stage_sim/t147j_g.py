# T147j Stage 130 퍼즐: 강화 TGF × 초거대 기둥 → 거대 요정 급유 → 원본 웜홀 → 밀기 2 → 자기꼬리 → 거대 플레어 → 불안정 웜홀 입구(임시 Goal, 반경 40, 드는 때가 A일 때만 승리).
# S = [L, a1, N1, g, N2]. l['ph'] = 불안정 웜홀 박자. python t147j_g.py gen|opt <seed> <secs> [in.json ...] → t147j_p_<seed>.json
import sys, json, time, math, copy, os, numpy as np, t147j_fast as F
W, H = 1340, 756; MF = 900; FAIL = {}; TG, SJ, GS, MT, FL = range(5); V_ = np.array
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=60): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
R_ = lambda p: F.M.PLANET[p['cls']][0]
def full(l, worm=True):
    l = dict(l); w = l.pop('w', None)
    if w and worm: l['worm'] = [dict(p=w[0], partner=1, off=(0., 0.)), dict(p=w[1], partner=0, off=(0., 0.))]
    if l.get('G'): l['GR'] = 40.
    return l
def go(l, X, maxf=MF, worm=True, **kw):
    q = F.run(full(l, worm), *X, maxf=maxf, **kw)
    if l.get('G'): L = np.broadcast_to(np.asarray(X[0], int).ravel(), q['res'].shape); t = (q['fr'] + L + l.get('ph', 0) - 1) % 240; q['w0'] = q['res'] == 1; q['w'] = q['w0'] & (t < 120)
    return q
def xy(l, S, maxf=MF): q = go(l, [[s] for s in S], maxf, trace=True); return q, V_([(a[0][0], a[1][0], a[2][0], a[3][0]) for a in q['tr']])
def side(T, k, off): h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*V_([-math.sin(h), math.cos(h)]), math.degrees(h)
def alive(q): return q['res'][0] in (0, 1)
def near(T, c): return int(np.argmin(np.hypot(*(T[:, :2] - c).T)))
def ok(l):
    P = l['planets']; p = [z['p'] for z in P]; w = l['w']; G = l.get('G')
    return all(inb(z, 52) for z in p) and l['ship'][0] > 60 and inb(l['ship'], 50) and all(inb(z, 55) for z in w) and dist(*w) > 260 and all(dist(z, q) > R_(P[i]) + 62 for z in w for i, q in enumerate(p)) \
        and all(dist(p[i], p[j]) > 165 for i in range(len(p)) for j in range(i)) and (len(p) < 5 or dist(p[FL], p[MT]) > R_(P[FL]) + R_(P[MT]) + 170) and dist(l['ship'], p[TG]) > 90 and .22 <= l['fuel'] <= .9 and 270 <= l['vmax'] <= 460 \
        and (G is None or (inb(G, 60) and all(dist(G, z) > 105 for z in p) and all(dist(G, z) > 130 for z in w) and G[0] > 850))
def gen(r):
    U = r.uniform; sg = lambda: float(r.choice([-1, 1])); S0 = rd((U(75, 130), U(130, 626)))
    l = dict(ship=S0, v0=rd(U(130, 200)*u(U(-25, 25))), wb=(0, 0, W, H), fuel=round(U(.3, .5), 2), margin=160., vmax=float(round(U(310, 420))), planets=[]); t = l['fuel']*60
    S = [int(U(0, 3600)), int(U(8, 80)), int(U(.4, .9)*t), 0, 0]
    T = xy(l, S)[1]; ks = [k for k in range(10, len(T)-2) if 200 < T[k, 0] < 330 and inb(T[k], 70)]
    if not ks: return no('tg')
    p, h = side(T, int(r.choice(ks)), sg()*U(95, 160)); l['planets'].append(dict(p=rd(p), cls=int(r.integers(0, 2)), ab='tgf', strong=True, phase=0.))
    if not inb(p, 52) or dist(p, S0) < 90: return no('tgp')
    for _ in range(8):
        l['planets'][0]['phase'] = round(U(0, 4), 2); q, T = xy(l, S); ks = [k for k in range(10, len(T)-2) if 400 < T[k, 0] < 540 and inb(T[k], 70)]
        if not ks: return no('sj')
        if q['fuel'][0] < l['fuel'] - .8*S[2]/60: break
    else: return no('sjl')
    k = int(r.choice(ks)); h = math.degrees(math.atan2(T[k, 3], T[k, 2])); a = h + sg()*U(50, 110); p = T[k, :2] - U(110, 200)*u(a); l['planets'].append(dict(p=rd(p), cls=int(r.integers(0, 2)), ab='giant', strong=True, dir=round(a % 360, 1), phase=0.))
    if not inb(p, 52) or dist(p, l['planets'][0]['p']) < 170: return no('sjp')
    for _ in range(6):
        l['planets'][1]['phase'] = round(U(0, 4), 2); q, T = xy(l, S); kk = [j for j in range(k, len(T)-2) if 600 < T[j, 0] < 780 and inb(T[j], 70)]
        if kk: break
    else: return no('gate')
    k = int(r.choice(kk)); p, h = side(T, k, sg()*U(100, 165)); to = math.degrees(math.atan2(*(T[k, :2] - p)[::-1])); l['planets'].append(dict(p=rd(p), cls=int(r.integers(0, 2)), ab='sprite', strong=True, fan=round((to + U(-50, 50)) % 360, 1)))
    if not inb(p, 55) or any(dist(p, z['p']) < 170 for z in l['planets'][:2]): return no('gsp')
    q, T = xy(l, S, 600)
    if q['sprite_f'][0] < 12: return no('gs0')
    e = near(T, p); ks = [k for k in range(e + 20, len(T)-2) if inb(T[k], 70) and dist(T[k], p) > 115]
    if not ks: return no('wi')
    ks = ks[:70]; best = None; b0 = S[1] + S[2]
    for _ in range(26):
        l2 = copy.deepcopy(l); S2 = list(S); k = int(r.choice(ks)); l2['w'] = [rd(T[k, :2]), rd((U(330, 960), U(70, 686)))]; P2 = l2['planets']
        if dist(*l2['w']) < 260 or any(dist(z, q['p']) < R_(q) + 75 for z in l2['w'] for q in P2): continue
        S2[3] = max(0, k + int(U(-10, 70)) - b0); S2[4] = int(U(.25, .7)*t); q, T2 = xy(l2, S2)
        if q['warped'][0] != 1: continue
        js = [j for j in range(k + 25, len(T2)-2) if inb(T2[j], 70)]
        if not js: continue
        j = int(r.choice(js[:110])); p, h = side(T2, j, sg()*U(80, 220)); P2.append(dict(p=rd(p), cls=int(r.integers(0, 2)), ab='mag', strong=True, spin=int(sg()), tail=round(U(0, 360), 1)))
        if not ok(l2): continue
        q, T2 = xy(l2, S2); js = [i for i in range(j + 25, len(T2)-2) if inb(T2[i], 70) and T2[i, 0] > 820]
        if not js: continue
        i = int(r.choice(js)); p, h = side(T2, i, sg()*U(85, 175)); P2.append(dict(p=rd(p), cls=int(r.integers(0, 2)), ab='magnetar', strong=True, spin=int(sg()), phase=round(U(0, 15), 2)))
        if not ok(l2): continue
        q, T2 = xy(l2, S2)
        if len(T2) < near(T2, p) + 30 or q['warped'][0] != 1: continue
        best = (l2, S2); break
    return best or no('rest')
def samples(l, S, n=14400, seed=7, nL=72):   # 절반 = 넓게(밀기 1 0~200f, 사이 0~320f), 절반 = 해법 S 둘레
    r = np.random.default_rng(seed); Ls = (np.arange(nL)*(3600//nL) + np.arange(nL)*7 % (3600//nL)); m = n//nL; h = m//2; t = int(round(l['fuel']*60)); I = lambda a, b, k=h: r.integers(max(0, int(a)), max(1, int(b)), k)
    return Ls, np.r_[I(0, 200, m-h), I(S[1]-45, S[1]+60)], I(3, t + 1, m), np.r_[I(0, 320, m-h), I(S[3]-70, S[3]+70)], I(3, t + 1, m)
def fl_(X): return [np.repeat(X[0], len(X[1]))] + [np.tile(x, len(X[0])) for x in X[1:]]
def res(l, X, key='w', **kw): return go(l, fl_(X), **kw)[key].reshape(len(X[0]), -1)
def z(X, i): X = list(X); X[i] = X[i]*0; return X
def off(l, k, it='ability_off'): l = copy.deepcopy(l); l['planets'][k]['item'] = it; return l
def bare(l, k): l = copy.deepcopy(l); l['planets'][k]['ab'] = None; return l
VAR = [('tg', TG), ('sj', SJ), ('gs', GS), ('mt', MT), ('fl', FL)]
C_ = 24; GX, GY = W//C_ + 1, H//C_ + 1; CC = np.stack(np.meshgrid((np.arange(GX) + .5)*C_, (np.arange(GY) + .5)*C_, indexing='ij'), -1).reshape(-1, 2)
def tmap(l, X, worm=True):
    q = go(l, fl_(X), worm=worm, trace=True); x = V_([t[0] for t in q['tr']], np.float32)[::3]; y = V_([t[1] for t in q['tr']], np.float32)[::3]; n = x.shape[1]; f = np.arange(len(x))[:, None]*3
    m = (f < np.where(q['res'] > 0, q['fr'], 9999)[None]) & (x > 0) & (x < W) & (y > 0) & (y < H); k, e = np.nonzero(m); B = np.zeros((n, GX, GY), bool); B[e, (x[k, e]//C_).astype(int), (y[k, e]//C_).astype(int)] = True
    D = B.copy(); D[:, 1:] |= B[:, :-1]; D[:, :-1] |= B[:, 1:]; D[:, :, 1:] |= B[:, :, :-1]; D[:, :, :-1] |= B[:, :, 1:]
    return D.reshape(len(X[0]), -1, GX*GY).sum(1)
def goal(l, S, n=3600):
    l = dict(l); l.pop('G', None); X = samples(l, S, n, 5, 36); m = len(X[1]); A0 = tmap(l, X); A = A0 > 0; den = np.maximum(A.sum(0), 1); Lw = A.mean(0); dens = A0.sum(0)/den/m; v = np.minimum(1, Lw/.5)*np.minimum(1, (dens/.08)**.7)
    for c in range(len(v)):
        if v[c] > 0 and not ok(dict(l, G=CC[c])): v[c] = 0
    if v.max() < .08: return 0., (0, 0), None
    T0 = np.maximum(A0.sum(0), 1); nw = tmap(l, X, False).sum(0)/T0; dr = [((tmap(l, z(X, i)) > 0) & A).sum(0)/den for i in (2, 4)]; id_ = tmap(l, [X[0]] + [np.zeros(1, int)]*4).sum(0) > 0
    mo = [tmap(bare(l, k), X).sum(0)/T0 for k in (MT, FL)]; v = v*np.where(id_, .1, 1)*(1 - .9*np.minimum(1, nw*4))
    for o in mo: v = v*(1 - .4*np.minimum(1, o))
    for d in dr: v = v*(1 - .92*d)
    c = int(np.argmax(v)); return float(v[c]), rd(CC[c]), (round(float(Lw[c]), 2), round(float(dens[c]), 3), [round(float(d[c]), 2) for d in dr], round(float(nw[c]), 2))
def idle(l, step=6): return int(go(l, (np.arange(0, 3600, step), 0, 0, 0, 0), 1300)['w0'].sum())
BD = np.arange(-9, 10); KI = [x.ravel() for x in np.meshgrid(range(5), range(19), indexing='ij')]
def bands(l, S, fn=None):
    k, i = KI; P = np.tile(V_(S, int), (len(k), 1)); d = BD[i]; P[np.arange(len(k)), k] += d; mv = (k == 1) | (k == 2); P[mv, 3] -= d[mv]; bad = (P[:, 1:] < 0).any(1); P[:, 1:] = np.maximum(P[:, 1:], 0); P[:, 0] %= 3600
    w = fn(P.T) if fn else go(l, P.T)['w']; out = []
    for h in (w & ~bad).reshape(5, 19):
        a = b = 9
        while h[9] and a > 0 and h[a-1]: a -= 1
        while h[9] and b < 18 and h[b+1]: b += 1
        out.append(int(b-a+1) if h[9] else 0)
    return out
def clip(x): return max(0., min(1., x))
def wins(X, w): i, j = np.where(w); return np.stack([X[0][i]] + [x[j] for x in X[1:]], 1)
def pick(l, V, k=20, m=300, fn=None):
    sc = V_([(np.abs(V - v) <= (80, 9, 6, 9, 6)).all(1).sum() for v in V[:m]]); B = [(sum(min(x, 10) for x in b) + 4*min(min(b), 9), b, V[q].tolist()) for q in np.argsort(-sc)[:k] for b in [bands(l, V[q].tolist(), fn)]]; return sorted(B, reverse=True)
def score(l, S, cur=0., n=14400, ph=False, q0=0.):   # 표본 둘(씨앗 7·21)의 낮은 쪽 = 표본에 맞춰진 배치 거르기
    a = score_(l, S, cur, n, ph, q0)
    if n <= 4000 or a['s'] <= cur or a['s'] <= 1e-3: return a
    b = score_(l, S, 0, n, False, 0, 21); a['s7'] = round(a['s'], 4); a['s'] = min(a['s'], b['s']); a['Lw2'] = b.get('Lw'); return a
def score_(l, S, cur=0., n=14400, ph=False, q0=0., seed=7):
    if cur > 0 and n > 4000 and not ph:   # 싼 거르기: 1/4 표본으로 절반도 안 되면 버림
        a = score_(l, S, 0, 3600)
        if a.get('n', 0) < 4 or a['s'] < max(.3*cur, .55*q0): return dict(a, s=0)
    X = samples(l, S, n, seed); q = go(l, fl_(X)); w0 = q['w0'].reshape(len(X[0]), -1)
    if w0.sum() < 12: return dict(s=w0.sum()*1e-6, n=int(w0.sum()))
    if ph or 'ph' not in l:
        t = (q['fr'].reshape(w0.shape) + X[0][:, None] - 1) % 240; best = (-1, 0)
        for p_ in range(0, 240, 10): ww = w0 & ((t + p_) % 240 < 120); lw = ww.any(1).mean(); bo = (ww.any(1) & (w0 & ~ww).any(1)).mean(); best = max(best, (min(lw, .2) - max(0, lw - .25) + .5*min(bo, .2) + .1*min(.6, float(ww.sum()/max(1, w0.sum()))), p_))
        l['ph'] = best[1]
    w = res(l, X); m = int(w.sum())
    if m < 12: return dict(s=m*1e-6, n=m)
    A = w.any(1); Lw = float(A.mean()); L0 = float(w0.any(1).mean()); dens = float(m/A.sum()/w.shape[1]); idl = idle(l); nw = int(res(l, X, worm=False).sum()); dr = [min(1., 2.5*float(v.sum())/m)*.7 + .3*float((v.any(1) & A).sum()/A.sum()) for i in (2, 4) for v in [res(l, z(X, i))]]
    o = dict(n=m, Lw=round(Lw, 3), L0=round(L0, 2), dens=round(dens, 4), nw=nw, idle=idl, drop=[round(x, 2) for x in dr]); s = min(1., (dens/.03)**.7)*clip(Lw/.17)*max(.05, 1-5*max(0, Lw-.27))*(.3 if idl else 1)*(1 - .9*min(1, 5*nw/m))
    o['both'] = round(float((A & (w0 & ~w).any(1)).sum()/A.sum()), 2); o['share'] = round(m/float(w0.sum()), 2); s *= .15 + .85*clip(o['both']/.5)
    for x in dr: s *= 1 - .88*x
    if s < cur or n <= 4000: return dict(o, s=s if n <= 4000 else 0)
    t = int(l['fuel']*60); ho = res(l, [X[0], np.arange(0, 330, 6), np.full(55, t + 40), np.zeros(55, int), np.zeros(55, int)]); o['hold'] = round(float((ho.any(1) & A).sum()/A.sum()), 2); s *= 1 - .7*o['hold']
    if s < cur: return dict(o, s=0)
    b = pick(l, wins(X, w))[0]; o['band'] = b[1]; o['sol'] = b[2]; q_, T_ = xy(l, b[2]); s *= 1. if T_[:, 1].min() > 20 and T_[:, 1].max() < H - 20 and T_[:, 0].min() > 20 and T_[:, 0].max() < W + 10 else .1; s *= clip((min(b[1])-1)/8)*.75 + .25*clip(b[0]/86); o['s'] = s; o['hd'] = round(math.degrees(math.atan2(T_[-1, 3], T_[-1, 2])))
    if s < cur: return dict(o, s=0)
    ch = {}
    for nm, k in VAR + [('gs0', GS), ('mt0', MT), ('fl0', FL), ('tg0', TG), ('sj0', SJ)]:
        w2 = res(bare(l, k) if nm[-1] == '0' else off(l, k), X); lost = float((w & ~w2).sum()/m); new = float((w2 & ~w).sum()/m); ch[nm] = (round(lost, 2), round(new, 2), round(float(w2.any(1).mean()), 2)); s *= .4 + .6*clip((lost + .6*new)/{'sj': .08, 'fl': .12, 'tg': .2, 'gs': .25}.get(nm, .3))
        if s < cur: return dict(o, s=0)
    o['ch'] = ch; o['s'] = s; return o
def move(l, S, r):   # 큰 바꾸기: 기둥·요정·섬광·거대 플레어 하나를 지금 해법 길 옆으로 옮겨 붙임(뒤에 goal로 입구를 다시 고름)
    l = copy.deepcopy(l); P = l['planets']; T = xy(l, S)[1]; U = r.uniform; k = int(r.choice([TG, SJ, SJ, GS, FL])); n = len(T)
    if n < 80: return l
    j = int(U(15, n*.6) if k in (TG, SJ) else U(S[1] + S[2], n*.75) if k == GS else U(n*.4, n - 20)); p, h = side(T, j, float(r.choice([-1, 1]))*(U(95, 165) if k != SJ else U(110, 220)))
    if k == SJ: a = h + float(r.choice([-1, 1]))*U(50, 130); p = T[j, :2] - U(110, 220)*u(a); P[k]['dir'] = round(a % 360, 1)
    if k == GS: P[k]['fan'] = round((math.degrees(math.atan2(*(T[j, :2] - p)[::-1])) + U(-50, 50)) % 360, 1)
    if k in (TG, SJ, FL): P[k]['phase'] = round(U(0, 15 if k == FL else 4), 2)
    P[k]['p'] = rd(p); return l
def mut(l, r, sc):
    l = copy.deepcopy(l); N = r.normal; P = l['planets']
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 16))
        if k < 5: P[k]['p'] = rd(V_(P[k]['p']) + N(0, 10*sc, 2))
        elif k == 5: P[MT]['tail'] = round((P[MT]['tail'] + N(0, 12*sc)) % 360, 1)
        elif k == 6: P[SJ]['dir'] = round((P[SJ]['dir'] + N(0, 8*sc)) % 360, 1); P[SJ]['phase'] = round((P[SJ]['phase'] + N(0, .3*sc)) % 4, 2)
        elif k == 7: P[GS]['fan'] = round((P[GS]['fan'] + N(0, 12*sc)) % 360, 1)
        elif k == 8: P[FL]['phase'] = round((P[FL]['phase'] + N(0, .6*sc)) % 15, 2)
        elif k == 9: P[TG]['phase'] = round((P[TG]['phase'] + N(0, .3*sc)) % 4, 2)
        elif k in (10, 11): l['w'][k-10] = rd(V_(l['w'][k-10]) + N(0, 14*sc, 2))
        elif k == 12: l['vmax'] = float(round(l['vmax'] + N(0, 12*sc))); l['fuel'] = round(float(l['fuel'] + N(-.015, .04*sc)), 2)
        elif k == 13: l['v0'] = rd(V_(l['v0']) + N(0, 5*sc, 2))
        elif k == 14: l['G'] = rd(V_(l['G']) + N(0, 14*sc, 2))
        else: q = P[int(r.integers(0, 5))]; q['cls'] = int(r.integers(0, 2))
    return l
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); K = int(os.environ.get('TOP', 6)); BIG = float(os.environ.get('BIG', .3)); ng = it = 0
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
            i = int(r.integers(len(pool))); o, l, S = pool[i]; big = r.random() < BIG; it += 1
            for _ in range(20):
                l2 = move(l, S, r) if big else mut(l, r, r.choice([.3, 1, 2]))
                if ok(l2): break
            else: continue
            if big or r.random() < .12: v, G, _ = goal(l2, S); l2['G'] = G if v > 0 else l2['G']
            o2 = score(l2, S, o['s'], ph=big or r.random() < .15, q0=o['q'] if 'q' in o else o.setdefault('q', score(l, S, 0, 3600)['s']))
            if o2['s'] > o['s']: pool[i] = (o2, l2, S)
        pool.sort(key=lambda o: -o[0]['s']); print('it', it)
    json.dump(pool, open(f't147j_p_{seed}.json', 'w'))
    for o in pool[:int(os.environ.get('SHOW', 4))]: print(o[0], o[2], [q['cls'] for q in o[1]['planets']])
