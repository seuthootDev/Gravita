# T147i Stage 129 본 맵 생성기: 혜성 줄 × 초거대 기둥 → 거대 요정 급유 → [본 맵 1] 주황 블랙홀 / [본 맵 2] ◆ 태양풍 띠 → 거대 플레어 마그네타 → 자기꼬리 → Goal.
# S = [L, a1, N1, g, N2] (본 맵 2). mode 0 = 띠·블랙홀 없음, 1 = 블랙홀, 2 = 띠. python t147i_g.py gen|opt <seed> <secs> [in.json ...] → t147i_p_<seed>.json
import sys, json, time, math, copy, os, numpy as np, t147i_fast as F
W, H = 1600, 756; MF = 800; FAIL = {}; SJ, GS, FL, MT = 0, 1, 2, 3; V_ = np.array
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=60): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def comets(c, item=None):
    a = math.radians(c['tilt']); d = np.array([math.sin(a), math.cos(a)])*c['up']; Lh = (H/2 + 172)/math.cos(a); T = 12.0; v = d*2*Lh/T; p = V_([c['x'], H/2]) - d*Lh
    return [dict(p=tuple(np.round(p, 2).tolist()), v=tuple(np.round(v, 3).tolist()), phase=round(c['ph'] + 4*k, 3), period=T, **({'item': item} if item else {})) for k in range(3)]
def full(l, mode=2):
    l = dict(l); q = l.get('cs'); w = l.pop('W', None); h = l.pop('O', None)
    if q: l['comet'] = comets(q, q.get('item'))
    if mode == 2 and w: l['wind'] = [w]
    if mode == 1 and h: l['tess'] = dict(hole=[tuple(h)], room=None, points=[]); l['fuel'] = l['tf']
    return l
def go(l, X, mode=2, maxf=MF, **kw): return F.run(full(l, mode), *X, maxf=maxf, **kw)
def xy(l, S, mode=2, maxf=MF): q = go(l, S, mode, maxf, trace=True); return q, V_([(a[0][0], a[1][0], a[2][0], a[3][0]) for a in q['tr']])
def side(T, k, off): h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*V_([-math.sin(h), math.cos(h)]), math.degrees(h)
def alive(q): return q['res'][0] in (0, 1)
def near(T, c): return int(np.argmin(np.hypot(*(T[:, :2] - c).T)))
R_ = lambda p: F.M.PLANET[p['cls']][0]
def ok(l):
    P = l['planets']; p = [z['p'] for z in P]; w = l['W']; a = u(w['ang']); b = V_([-a[1], a[0]]); c = V_(w['p']); O = l['O']; G = l.get('G')
    cor = [c + i*a*w['size'][0]/2 + j*b*w['size'][1]/2 for i in (-1, 1) for j in (-1, 1)]
    def box(q, m): d = V_(q) - c; return max(abs(d@a) - w['size'][0]/2, abs(d@b) - w['size'][1]/2) > m
    return all(inb(z, 52) for z in p) and l['ship'][0] > 70 and inb(l['ship'], 60) and all(inb(z, 8) for z in cor) and inb(O, 90) and all(dist(O, z) > 165 for z in p) and box(O, 62) and all(box(z, R_(P[i]) + 12) for i, z in enumerate(p)) \
        and all(dist(p[i], p[j]) > 165 for i in range(4) for j in range(i)) and dist(p[FL], p[MT]) > R_(P[FL]) + R_(P[MT]) + 170 and dist(l['ship'], p[SJ]) > 100 and .3 <= l['fuel'] <= .9 and 290 <= l['vmax'] <= 480 \
        and abs(l['cs']['x'] - p[SJ][0]) > 75 and l['cs']['x'] - l['ship'][0] > 90 and p[GS][0] - l['cs']['x'] > 120 \
        and (G is None or (inb(G, 60) and all(dist(G, z) > 100 for z in p) and dist(G, O) > 110 and box(G, 40) and G[0] > 900))
def gen(r):
    U = r.uniform; sg = lambda: float(r.choice([-1, 1])); S0 = rd((U(80, 120), U(170, 590)))
    l = dict(ship=S0, v0=rd(U(140, 210)*u(U(-25, 25))), wb=(0, 0, W, H), fuel=round(U(.35, .6), 2), tf=.6, margin=160., vmax=float(round(U(330, 430))), planets=[]); t = l['fuel']*60
    S = [int(U(0, 3600)), int(U(5, 70)), int(U(.4, .9)*t), 0, 0]; l['cs'] = dict(x=round(U(215, 300), 1), tilt=round(U(-14, 14), 1), up=int(sg()), ph=round(U(0, 4), 2))
    T = xy(dict(l, cs=None), S)[1]; ks = [k for k in range(10, len(T)-2) if 370 < T[k, 0] < 470 and inb(T[k], 80)]
    if not ks: return no('sj')
    k = int(r.choice(ks)); h = math.degrees(math.atan2(T[k, 3], T[k, 2])); a = h + sg()*U(50, 110); p = T[k, :2] - U(110, 200)*u(a); l['planets'].append(dict(p=rd(p), cls=int(r.integers(0, 2)), ab='giant', strong=True, dir=round(a % 360, 1), phase=0.))
    if not inb(p, 52): return no('sjp')
    for _ in range(8):
        l['planets'][0]['phase'] = round(U(0, 4), 2); S[0] = int(U(0, 3600)); q, T = xy(l, S, maxf=400)
        if alive(q) or T.shape[0] > 200: break
    else: return no('gate')
    k = [k for k in range(20, len(T)-2) if 540 < T[k, 0] < 690 and inb(T[k], 70)]
    if not k: return no('gs')
    k = int(r.choice(k)); p, h = side(T, k, sg()*U(100, 165)); to = math.degrees(math.atan2(*(T[k, :2] - p)[::-1])); l['planets'].append(dict(p=rd(p), cls=int(r.integers(0, 2)), ab='sprite', strong=True, fan=round((to + U(-50, 50)) % 360, 1)))
    if not inb(p, 55) or dist(p, l['planets'][0]['p']) < 170: return no('gsp')
    q, T = xy(l, S, maxf=600)
    if q['sprite_f'][0] < 12: return no('gs0')
    e = near(T, p); ks = [k for k in range(e + 20, len(T)-2) if inb(T[k], 80) and 720 < T[k, 0] < 950]
    if not ks: return no('w')
    k = int(r.choice(ks)); h = math.degrees(math.atan2(T[k, 3], T[k, 2])); l['W'] = dict(p=rd(T[k, :2]), size=(round(U(150, 250)), round(U(100, 160))), ang=round(h + sg()*U(50, 130), 1), acc=120.0, strong=True)
    ho = [j for j in range(k + 25, len(T)-2) if inb(T[j], 95) and dist(T[j], l['W']['p']) > 170]
    if not ho: return no('hole')
    l['O'] = rd(T[int(r.choice(ho)), :2]); b0 = S[1] + S[2]; best = None
    for _ in range(14):
        l2 = copy.deepcopy(l); S2 = list(S); S2[3] = max(0, k + int(U(-30, 60)) - b0); S2[4] = int(U(.25, .7)*t); q, T = xy(l2, S2); ks = [j for j in range(k + 25, len(T)-2) if inb(T[j], 70) and 880 < T[j, 0] < 1250]
        if not ks: continue
        j = int(r.choice(ks)); p, h = side(T, j, sg()*U(85, 175)); l2['planets'].append(dict(p=rd(p), cls=int(r.integers(0, 2)), ab='magnetar', strong=True, spin=int(sg()), phase=round(U(0, 15), 2)))
        if not inb(p, 60) or dist(p, l2['O']) < 170: continue
        q, T = xy(l2, S2); e = near(T, p)
        if not alive(q) and len(T) < e + 40: continue
        ks = [j for j in range(e + 25, len(T)-2) if inb(T[j], 60) and T[j, 0] > 1080]
        if not ks: continue
        j = int(r.choice(ks)); p, h = side(T, j, sg()*U(80, 260)); l2['planets'].append(dict(p=rd(p), cls=int(r.integers(0, 2)), ab='mag', strong=True, spin=int(sg()), tail=round(U(0, 360), 1)))
        if ok(l2): best = (l2, S2); break
    return best or no('fl')
def samples(l, S, n=10800, seed=7, nL=48):
    r = np.random.default_rng(seed); Ls = (np.arange(nL)*(3600//nL) + np.arange(nL)*7 % (3600//nL)); m = n//nL; t = int(round(l['fuel']*60)); I = lambda a, b: r.integers(max(0, int(a)), max(1, int(b)), m)
    return Ls, I(S[1]-50, S[1]+60), I(3, t + 1), I(S[3]-70, S[3]+70), I(3, t + 1)
def fl_(X): return [np.repeat(X[0], len(X[1]))] + [np.tile(x, len(X[0])) for x in X[1:]]
def res(l, X, mode=2, key='res', **kw): return go(l, fl_(X), mode, **kw)[key].reshape(len(X[0]), -1)
def z(X, i): X = list(X); X[i] = X[i]*0; return X
def off(l, k, it='ability_off'):
    l = copy.deepcopy(l); (l[k] if isinstance(k, str) else l['planets'][k])['item'] = it; return l
VAR = [('sj', SJ), ('gs', GS), ('fl', FL), ('mt', MT), ('W', 'W'), ('com', 'cs')]
C_ = 24; GX, GY = W//C_ + 1, H//C_ + 1; CC = np.stack(np.meshgrid((np.arange(GX) + .5)*C_, (np.arange(GY) + .5)*C_, indexing='ij'), -1).reshape(-1, 2)
def tmap(l, X, mode=2):
    q = go(l, fl_(X), mode, trace=True); x = V_([t[0] for t in q['tr']], np.float32)[::3]; y = V_([t[1] for t in q['tr']], np.float32)[::3]; n = x.shape[1]; f = np.arange(len(x))[:, None]*3
    m = (f < np.where(q['res'] > 0, q['fr'], 9999)[None]) & (x > 0) & (x < W) & (y > 0) & (y < H); k, e = np.nonzero(m); B = np.zeros((n, GX, GY), bool); B[e, (x[k, e]//C_).astype(int), (y[k, e]//C_).astype(int)] = True
    D = B.copy(); D[:, 1:] |= B[:, :-1]; D[:, :-1] |= B[:, 1:]; D[:, :, 1:] |= B[:, :, :-1]; D[:, :, :-1] |= B[:, :, 1:]
    return D.reshape(len(X[0]), -1, GX*GY).sum(1)
def goal(l, S, n=3600):
    l = dict(l); l.pop('G', None); X = samples(l, S, n, 5, 36); m = len(X[1]); A0 = tmap(l, X); A = A0 > 0; den = np.maximum(A.sum(0), 1); Lw = A.mean(0); dens = A0.sum(0)/den/m; v = np.minimum(1, Lw/.3)*np.minimum(1, (dens/.05)**.7)
    for c in range(len(v)):
        if v[c] > 0 and not ok(dict(l, G=CC[c])): v[c] = 0
    if v.max() < .08: return 0., (0, 0), None
    nw = tmap(l, X, 0).sum(0)/np.maximum(A0.sum(0), 1); dr = [((tmap(l, z(X, i)) > 0) & A).sum(0)/den for i in (2, 4)]; id_ = tmap(l, [X[0]] + [np.zeros(1, int)]*4).sum(0) > 0; mt = copy.deepcopy(l); mt['planets'] = mt['planets'][:3]; mo = tmap(mt, X).sum(0)/np.maximum(A0.sum(0), 1)
    v = v*np.where(id_, .1, 1)*(1 - .9*np.minimum(1, nw*4))*(1 - .5*np.minimum(1, mo))
    for d in dr: v = v*(1 - .92*d)
    c = int(np.argmax(v)); return float(v[c]), rd(CC[c]), (round(float(Lw[c]), 2), round(float(dens[c]), 3), [round(float(d[c]), 2) for d in dr], round(float(nw[c]), 2))
def idle(l, mode, step=6): return int(np.isin(go(l, (np.arange(0, 3600, step), 0, 0, 0, 0), mode, 1300)['res'], (1, 17)).sum())
BD = np.arange(-9, 10); KI = [x.ravel() for x in np.meshgrid(range(5), range(19), indexing='ij')]
def bands(l, S, mode=2, code=1, got=False):
    k, i = KI; P = np.tile(V_(S, int), (len(k), 1)); d = BD[i]; P[np.arange(len(k)), k] += d; mv = (k == 1) | (k == 2); P[mv, 3] -= d[mv]; bad = (P[:, 1:] < 0).any(1); P[:, 1:] = np.maximum(P[:, 1:], 0); P[:, 0] %= 3600
    q = go(l, P.T, mode); out = []
    for h in ((q['res'] == code) & (q['got'] if got else True) & ~bad).reshape(5, 19):
        a = b = 9
        while h[9] and a > 0 and h[a-1]: a -= 1
        while h[9] and b < 18 and h[b+1]: b += 1
        out.append(int(b-a+1) if h[9] else 0)
    return out
def clip(x): return max(0., min(1., x))
def wins(X, w): i, j = np.where(w); return np.stack([X[0][i]] + [x[j] for x in X[1:]], 1)
def pick(l, V, k=20, m=300, **kw):
    sc = V_([(np.abs(V - v) <= (80, 9, 6, 9, 6)).all(1).sum() for v in V[:m]]); B = [(sum(min(x, 10) for x in b) + 4*min(min(b), 9), b, V[q].tolist()) for q in np.argsort(-sc)[:k] for b in [bands(l, V[q].tolist(), **kw)]]; return sorted(B, reverse=True)
def score(l, S, cur=0., n=9600):
    X = samples(l, S, n); w = res(l, X) == 1; m = int(w.sum())
    if m < 12: return dict(s=m*1e-6, n=m)
    A = w.any(1); Lw = float(A.mean()); dens = float(m/A.sum()/w.shape[1]); idl = idle(l, 2); nw = int((res(l, X, 0) == 1).sum()); dr = [float(((res(l, z(X, i)) == 1).any(1) & A).sum()/A.sum()) for i in (2, 4)]
    o = dict(n=m, Lw=round(Lw, 3), dens=round(dens, 4), nw=nw, idle=idl, drop=[round(x, 2) for x in dr]); s = min(1., (dens/.03)**.7)*clip(Lw/.25)*max(.05, 1-5*max(0, Lw-.31))*(.3 if idl else 1)*(1 - .9*min(1, 5*nw/m))
    for x in dr: s *= 1 - .88*x
    if s < cur: return dict(o, s=0)
    a_, n_ = [x.ravel() for x in np.meshgrid(np.arange(0, 121, 8), np.arange(4, int(l['tf']*60) + 1, 4))]; q = go(l, fl_((X[0], a_, n_, a_*0, a_*0)), 1); c = (q['res'] == 17).reshape(len(X[0]), -1); Lc = float(c.any(1).mean()); i1 = idle(l, 1, 12); g1 = int((q['res'] == 1).sum()); c1 = float(c.mean())
    o['m1'] = (round(Lc, 2), round(c1, 3), i1, g1); s *= clip(Lc/.25)*max(.2, 1 - 2*max(0, Lc - .36))*clip(c1/.03)*(1/(1 + i1/10))*(.6 if g1 else 1)
    if s < cur: return dict(o, s=0)
    b = pick(l, wins(X, w))[0]; o['band'] = b[1]; o['sol'] = b[2]; T_ = xy(l, b[2])[1]; s *= 1. if T_[:, 1].min() > 20 and T_[:, 1].max() < H - 20 and T_[:, 0].max() < W - 20 else .1; s *= clip((min(b[1])-1)/8)*.75 + .25*clip(b[0]/86); o['s'] = s
    if s < cur: return dict(o, s=0)
    ch = {}
    for nm, k in VAR + [('mt0', MT), ('fl0', FL), ('gs0', GS)]:
        l2 = off(l, k) if nm[-1] != '0' else copy.deepcopy(l)
        if nm[-1] == '0': l2['planets'][k] = dict(l2['planets'][k], ab=None)
        w2 = res(l2, X) == 1; lost = float((w & ~w2).sum()/m); new = float((w2 & ~w).sum()/m); ch[nm] = (round(lost, 2), round(new, 2), round(float(w2.any(1).mean()), 2)); s *= (.25 + .75*clip((lost + .6*new)/.3)) if nm in ('sj', 'com') else .5 + .5*clip((lost + .4*new)/.4)
        if nm in ('fl', 'fl0'): s *= .4 + .6*clip((float(w2.any(1).mean())/Lw - 1)/(.25 if nm == 'fl' else .45))
        if s < cur: return dict(o, s=0)
    o['ch'] = ch; o['s'] = s; return o
def mut(l, r, sc):
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 15))
        if k < 4: q = l['planets'][k]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2))
        elif k == 4: q = l['planets'][MT]; q['tail'] = round((q['tail'] + N(0, 12*sc)) % 360, 1)
        elif k == 5: q = l['planets'][SJ]; q['dir'] = round((q['dir'] + N(0, 8*sc)) % 360, 1); q['phase'] = round((q['phase'] + N(0, .3*sc)) % 4, 2)
        elif k == 6: q = l['planets'][GS]; q['fan'] = round((q['fan'] + N(0, 12*sc)) % 360, 1)
        elif k == 7: q = l['planets'][FL]; q['phase'] = round((q['phase'] + N(0, .6*sc)) % 15, 2)
        elif k == 8: l['O'] = rd(V_(l['O']) + N(0, 16*sc, 2))
        elif k == 9: l['vmax'] = float(round(l['vmax'] + N(0, 12*sc))); l['fuel'] = round(float(l['fuel'] + N(0, .04*sc)), 2)
        elif k == 10: l['v0'] = rd(V_(l['v0']) + N(0, 5*sc, 2))
        elif k == 11: q = l['cs']; q['x'] = round(q['x'] + N(0, 10*sc), 1); q['ph'] = round((q['ph'] + N(0, .3*sc)) % 4, 2)
        elif k == 12: q = l['W']; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2)); q['ang'] = round(q['ang'] + N(0, 8*sc), 1); q['size'] = [round(float(np.clip(q['size'][0] + N(0, 12*sc), 120, 270))), round(float(np.clip(q['size'][1] + N(0, 8*sc), 80, 170)))]
        elif k == 13: l['G'] = rd(V_(l['G']) + N(0, 14*sc, 2))
        else: q = l['planets'][int(r.integers(0, 4))]; q['cls'] = int(r.integers(0, 2))
    return l
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); K = int(os.environ.get('TOP', 6)); ng = it = 0
    if md == 'gen':
        C = []
        while time.time() - t0 < secs:
            ng += 1; x = gen(r)
            if not x: continue
            l, S = x; it += 1; v, G, info = goal(l, S)
            if v < .12: no('goal'); continue
            l['G'] = G; o = score(l, S); C.append((dict(o, v=round(v, 2), info=info), l, o.get('sol', S)))
        C.sort(key=lambda o: -o[0]['s']); pool = C[:K]; print('gen', ng, 'built', it, 'scored', len(C), FAIL, round(time.time()-t0))
    else:
        pool = sorted([(score(l, S), l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))[:K]], key=lambda o: -o[0]['s'])[:K]; print([round(o[0]['s'], 4) for o in pool], round(time.time()-t0), flush=True)
        while time.time() - t0 < secs:
            i = int(r.integers(len(pool))); o, l, S = pool[i]; l2 = mut(l, r, r.choice([.3, 1, 2])); it += 1
            if not ok(l2): continue
            if r.random() < .15: v, G, _ = goal(l2, S); l2['G'] = G if v > 0 else l2['G']
            o2 = score(l2, S, o['s'])
            if o2['s'] > o['s']: pool[i] = (o2, l2, o2.get('sol', S))
        pool.sort(key=lambda o: -o[0]['s']); print('it', it)
    json.dump(pool, open(f't147i_p_{seed}.json', 'w'))
    for o in pool[:int(os.environ.get('SHOW', 4))]: print(o[0], o[2], [q['cls'] for q in o[1]['planets']])
