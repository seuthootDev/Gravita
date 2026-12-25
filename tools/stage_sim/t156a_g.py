# T156a Stage 141: 혜성 × 밀리초 펄서 박자 출발 → 김(용암·액체질소 겹침) 안 밀기 1 → 행성 M → 거대 요정 급유² → 캐링턴 안 밀기 2 → 가속 반사판 → Goal.
# S = [L, a1, N1, g, N2]. python t156a_g.py gen|opt <seed> <secs> [in.json ...] → t156a_p_<seed>.json. 박자는 모두 240의 약수(t152a_fast 묶음).
import sys, json, time, math, copy, os, numpy as np, t152a_fast as F, sim42 as S42
W, H = 1600, 756; MF = 900; FAIL = {}; PER = 240; V_ = np.array
LZ = (S42.PLANET[0][0] + S42.HEAT_MARGIN)*S42.STRONG_ZONE; IZ = (S42.PLANET[0][0] + S42.FROST_MARGIN)*S42.STRONG_ZONE
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=60): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1; return None
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def full(l):  # 혜성 흐름 → 혜성 셋(12초 주기, 4초 간격, 시작·끝 맵 밖) — t152a 그대로
    l = dict(l); c = l.get('cs')
    if c:
        a = math.radians(c['tilt']); d = np.array([math.sin(a), math.cos(a)])*c['up']; Lh = (H/2 + 172)/math.cos(a); T = 12.0; v = d*2*Lh/T; p = V_([c['x'], H/2]) - d*Lh
        l['comet'] = [dict(p=tuple(np.round(p, 2).tolist()), v=tuple(np.round(v, 3).tolist()), phase=round(c['ph'] + 4*k, 3), period=T, **({'item': c['item']} if c.get('item') else {})) for k in range(3)]
    return l
def go(l, X, maxf=MF, **kw): return F.run(full(l), *X, maxf=maxf, **kw)
def trc(q, e=0): return V_([(a[0][e], a[1][e], a[2][e], a[3][e]) for a in q['tr']])
def xy(l, S, maxf=MF): q = go(l, S, maxf, trace=True); return q, trc(q)
def side(T, k, off): h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*V_([-math.sin(h), math.cos(h)]), math.degrees(h)
def near(T, c): return int(np.argmin(np.hypot(*(T[:, :2] - c).T)))
def ab(l, k): return [p for p in l['planets'] if p.get('ab') == k][0]
def insteam(l, p):
    return dist(p, ab(l, 'fire')['p']) < LZ and dist(p, ab(l, 'ice')['p']) < IZ
def ok(l):
    P = [p['p'] for p in l['planets']]; pu = l['pulsar'][0]['p']; g = l['geo'][0]; rf = l['refl'][0]; G = l.get('G'); s = l['ship']
    a = rf['ang']; e = [V_(rf['p']) + k*rf['len']/2*V_([math.cos(a), math.sin(a)]) for k in (-1, 1)]
    pts = P + [pu]
    return all(inb(p, 55) for p in P) and inb(pu, 40) and inb(g['p'], 40) and all(inb(x, 20) for x in e) and inb(s, 55) and s[0] < 130 \
        and all(dist(p, q) > 100 for i, p in enumerate(pts) for q in pts[i+1:]) and all(dist(p, s) > 120 for p in pts) \
        and all(dist(p, rf['p']) > 90 for p in pts) and .3 <= l['fuel'] <= .8 and 300 <= l['vmax'] <= 460 and l['cs']['x'] - s[0] > 90 \
        and (G is None or (inb(G, 55) and G[0] > 1150 and all(dist(G, p) > 95 for p in pts) and dist(G, rf['p']) > 60))
def gen(r):
    U = r.uniform; sg = lambda: float(r.choice([-1, 1]))
    l = dict(ship=rd((U(70, 110), U(200, 560))), v0=rd(U(150, 215)*u(U(-25, 25))), wb=(0, 0, W, H), fuel=round(U(.35, .7), 2), margin=160., vmax=float(round(U(320, 440))),
             planets=[], pulsar=[], geo=[], refl=[], cs=dict(x=round(U(200, 300), 1), tilt=round(U(-14, 14), 1), up=int(sg()), ph=round(U(0, 4), 2)))
    t = l['fuel']*60; S = [int(U(0, 240)), 0, 0, 0, 0]
    q, T = xy(dict(l, cs=None), S)
    def at(T, a, b, m=80, k0=3):
        k = [k for k in range(k0, len(T)-2) if a < T[k, 0] < b and inb(T[k], m)]; return int(r.choice(k)) if k else None
    k = at(T, 230, 360)
    if k is None: return no('pu')
    l['pulsar'] = [dict(p=rd(side(T, k, sg()*U(float(os.environ.get("PUL", 140)), float(os.environ.get("PUH", 230))))[0]), on=1.0, off=1.0, phase=round(U(0, 1), 2), strong=True)]
    q, T = xy(dict(l, cs=None), S); k = at(T, 400, 580)
    if k is None: return no('st')
    s1 = sg(); l['planets'] = [dict(p=rd(side(T, k, s1*U(105, 140))[0]), cls=0, ab='fire', strong=True), dict(p=rd(side(T, k, -s1*U(85, 115))[0]), cls=0, ab='ice', strong=True)]
    q, T = xy(dict(l, cs=None), S); st = [i for i in range(len(T)) if insteam(l, T[i, :2])]
    if len(st) < 6 or q['res'][0] in (8,): return no('steam')
    S[1] = st[0] + int(U(0, .6)*len(st)); S[2] = int(U(.45, .95)*t)
    q, T = xy(dict(l, cs=None), S); k = at(T, 660, 880, 90, S[1])
    if k is None: return no('M')
    l['planets'].append(dict(p=rd(side(T, k, sg()*U(150, 220))[0]), cls=1))
    q, T = xy(dict(l, cs=None), S); k = at(T, 860, 1060, 90, S[1])
    if k is None: return no('spr')
    c = int(r.choice([0, 1])); b = S42.PLANET[c][0]; p, _ = side(T, k, sg()*U(b + 45, S42.PLANET[c][1] - 35)); fan = math.degrees(math.atan2(T[k, 1]-p[1], T[k, 0]-p[0]))
    l['planets'].append(dict(p=rd(p), cls=c, ab='sprite', fan=round(fan, 1), strong=True))
    q, T = xy(dict(l, cs=None), S)
    if q['sprite_f'][0] < 4: return no('sprf')
    k = at(T, 1040, 1260, 90, S[1] + S[2])
    if k is None: return no('geo')
    l['geo'] = [dict(p=rd(side(T, k, U(-30, 30))[0]), r=round(U(70, 115), 1), flip=float(r.choice([2.0, 4.0])), phase=round(U(0, 4), 2), strong=True)]
    gi = [i for i in range(S[1] + S[2], len(T)) if dist(T[i, :2], l['geo'][0]['p']) < l['geo'][0]['r']]
    if not gi: return no('gin')
    S[3] = max(3, gi[0] + int(U(0, 18)) - S[1] - S[2]); S[4] = int(U(.4, .95)*t)
    q, T = xy(dict(l, cs=None), S); k = at(T, 1220, 1440, 70, S[1] + S[2] + S[3])
    if k is None: return no('rf')
    h = math.atan2(T[k, 3], T[k, 2]); a = h + math.pi/2 + sg()*math.radians(U(25, 60))
    l['refl'] = [dict(p=rd(T[k, :2] + 8*V_([math.cos(h), math.sin(h)])), ang=round(a, 3), len=round(U(90, 150)), boost=True)]
    q, T = xy(dict(l, cs=None), S)
    if q['bounces'][0] < 1: return no('bnc')
    if not ok(l): return no('ok')
    return l, S
def samples(l, S, n=9600, seed=7, nL=40):
    r = np.random.default_rng(seed); Ls = np.arange(nL)*PER//nL; m = n//nL; t = int(round(l['fuel']*60)); I = lambda a, b: r.integers(max(0, int(a)), max(1, int(b)), m); h = m//2
    return Ls, np.r_[I(S[1]-50, S[1]+60)[:h], I(0, 200)[h:]], I(3, t + 1), np.r_[I(S[3]-60, S[3]+70)[:h], I(0, 300)[h:]], I(3, t + 1)
def fl_(X): return [np.repeat(X[0], len(X[1]))] + [np.tile(x, len(X[0])) for x in X[1:]]
def res(l, X, key='res', **kw): return go(l, fl_(X), **kw)[key].reshape(len(X[0]), -1)
def z(X, i): X = list(X); X[i] = X[i]*0; return X
def pidx(l, nm): return [i for i, p in enumerate(l['planets']) if p.get('ab') == nm or (nm == 'M' and not p.get('ab'))][0]
def key(l, nm): return {'lava': ('planets', pidx(l, 'fire')), 'ln2': ('planets', pidx(l, 'ice')), 'spr': ('planets', pidx(l, 'sprite')), 'M': ('planets', pidx(l, 'M')),
                        'ms': ('pulsar', 0), 'car': ('geo', 0), 'ref': ('refl', 0), 'comet': 'cs'}[nm]
def off(l, k, it='ability_off'):
    l = copy.deepcopy(l); (l['cs'] if k == 'cs' else l[k[0]][k[1]])['item'] = it; return l
def rm(l, k):
    l = copy.deepcopy(l)
    if k == 'cs': l.pop('cs')
    else: l[k[0]].pop(k[1])
    return l
def var(l, nm):  # 강화판 → 원본(혜성 = 꼬리 끔, 반사판 = 원본 × 0.9)
    k = key(l, nm)
    if nm == 'ref': l = copy.deepcopy(l); l['refl'][0]['boost'] = False; return l
    if nm == 'ms': l = copy.deepcopy(l); l['pulsar'][0]['strong'] = False; return l
    if nm in ('lava', 'ln2', 'spr', 'car'): l = copy.deepcopy(l); o = l[k[0]][k[1]]; o['strong'] = False; return l
    return off(l, k)
VAR = ['lava', 'ln2', 'ms', 'comet', 'spr', 'car', 'ref']; REM = ['lava', 'ln2', 'ms', 'spr', 'car', 'ref', 'M']
C_ = 24; GX, GY = W//C_ + 1, H//C_ + 1; CC = np.stack(np.meshgrid((np.arange(GX) + .5)*C_, (np.arange(GY) + .5)*C_, indexing='ij'), -1).reshape(-1, 2)
def tmap(l, X, **kw):
    q = go(l, fl_(X), trace=True, **kw); x = V_([t[0] for t in q['tr']], np.float32)[::3]; y = V_([t[1] for t in q['tr']], np.float32)[::3]; n = x.shape[1]; f = np.arange(len(x))[:, None]*3
    m = (f < np.where(q['res'] > 0, q['fr'], 9999)[None]) & (x > 0) & (x < W) & (y > 0) & (y < H); k, e = np.nonzero(m); B = np.zeros((n, GX, GY), bool); B[e, (x[k, e]//C_).astype(int), (y[k, e]//C_).astype(int)] = True
    D = B.copy(); D[:, 1:] |= B[:, :-1]; D[:, :-1] |= B[:, 1:]; D[:, :, 1:] |= B[:, :, :-1]; D[:, :, :-1] |= B[:, :, 1:]
    return D.reshape(len(X[0]), -1, GX*GY).sum(1)
def goal(l, S, n=3000):
    l = dict(l); l.pop('G', None); X = samples(l, S, n, 5, 30); m = len(X[1]); A0 = tmap(l, X); A = A0 > 0; den = np.maximum(A.sum(0), 1); T0 = np.maximum(A0.sum(0), 1); Lw = A.mean(0); dens = A0.sum(0)/den/m
    v = np.minimum(1, Lw/.2)*np.minimum(1, (dens/.05)**.7)*(CC[:, 0] > 1150)
    for c in np.nonzero(v > 0)[0]:
        if not ok(dict(l, G=tuple(CC[c]))): v[c] = 0
    if v.max() < .08: return 0., (0, 0), None
    dr = [tmap(l, z(X, 2)).sum(0)/T0, tmap(l, z(X, 4)).sum(0)/T0, tmap(rm(l, key(l, 'spr')), X).sum(0)/T0]
    id_ = tmap(l, [X[0]] + [np.zeros(1, int)]*4).sum(0) > 0
    v = v*np.where(id_, .05, 1)
    for d in dr: v = v*(1 - .95*np.minimum(1, 2*d))
    c = int(np.argmax(v)); return float(v[c]), rd(CC[c]), (round(float(Lw[c]), 2), round(float(dens[c]), 3), [round(float(d[c]), 2) for d in dr])
def idle(l, step=1): return int((go(l, (np.arange(0, PER, step), 0, 0, 0, 0), 1400)['res'] == 1).sum())
BD = np.arange(-9, 10); KI = [x.ravel() for x in np.meshgrid(range(5), range(19), indexing='ij')]
def bands(l, S, got=False):  # t152a 그대로: 뒤 조작은 절대 프레임 고정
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
def pick(l, V, k=16, m=300, **kw):
    if len(V) > m: V = V[np.random.default_rng(3).permutation(len(V))]
    sc = V_([(np.abs(V - v) <= (8, 9, 6, 9, 6)).all(1).sum() for v in V[:m]]); B = [(sum(min(x, 12) for x in b) + 4*min(min(b), 10), b, V[q].tolist()) for q in np.argsort(-sc)[:k] for b in [bands(l, V[q].tolist(), **kw)]]; return sorted(B, reverse=True)
def hold(l):
    t = int(round(l['fuel']*60)); a = np.arange(0, 260, 4); return float((res(l, [np.arange(0, PER, 8), a, a*0 + 2*t, a*0, a*0]) == 1).any(1).mean())
def steamfrac(l, V, m=240):  # 이긴 입력의 밀기 1 시작 자리가 김 안인 비율 · 밀기 2 시작이 캐링턴 안인 비율
    V = V[:m]; q = go(l, V.T, 700, trace=True); tr = q['tr']; g = l['geo'][0]; a = 0; b = 0
    for e, v in enumerate(V):
        f1 = min(int(v[1]), len(tr)-1); f2 = min(int(v[1] + v[2] + v[3]), len(tr)-1); p1 = (tr[f1][0][e], tr[f1][1][e]); p2 = (tr[f2][0][e], tr[f2][1][e])
        a += insteam(l, p1); b += dist(p2, g['p']) < g['r']
    return a/len(V), b/len(V)
def score(l, S, cur=0., n=int(os.environ.get("NS", 9600))):
    X = samples(l, S, n); q = go(l, fl_(X)); w = (q['res'] == 1).reshape(len(X[0]), -1); m = int(w.sum())
    if m < 12: return dict(s=m*1e-6, n=m)
    A = w.any(1); Lw = float(A.mean()); dens = float(m/A.sum()/w.shape[1]); s = min(1., (dens/.03)**.7)*clip(Lw/.15)*max(.05, 1 - 6*max(0, Lw - .27)); o = dict(n=m, Lw=round(Lw, 3), dens=round(dens, 4))
    if s < cur: return dict(o, s=0)
    r_ = np.random.default_rng(3); I = lambda a, b: r_.integers(a, b, 320); t = int(round(l['fuel']*60)); Y = [np.arange(4, PER, 8), I(0, 200), I(3, t + 1), I(0, 300), I(3, t + 1)]; m_ = max(20, int((res(l, Y) == 1).sum()))
    dr = [float((res(l, z(Y, i)) == 1).sum()/m_) for i in (2, 4)] + [float((res(rm(l, key(l, 'spr')), Y) == 1).sum()/m_)]; o['drop'] = [m_] + [round(x, 3) for x in dr]
    for i_, x in enumerate(dr):
        if not (i_ == 1 and os.environ.get('NO2')): s *= 1/(1 + 15*x)  # NO2 = 밀기 2 빼기 기준 뺌(INBOX 2026-12-26 00:00 ①)
    if s < cur: return dict(o, s=0)
    V = wins(X, w); V = V[np.random.default_rng(1).permutation(len(V))]; sf, gf = steamfrac(l, V); o['steam'] = (round(sf, 2), round(gf, 2)); s *= (.2 + .8*clip(sf/.8))*(.5 + .5*clip(gf/.7))
    if s < cur: return dict(o, s=0)
    il = idle(l); h = hold(l); o['idle'] = il; o['hold'] = round(h, 2); s *= 1/(1 + il/2*(8 if os.environ.get('NO2') else 1))/(1 + 6*h)
    if s < cur: return dict(o, s=0)
    us = q['used'].reshape(w.shape); w2 = w & (us <= .9)
    if w2.sum() < 8: s *= .4; w2 = w
    b = pick(l, wins(X, w2))[0]; o['band'] = b[1]; o['sol'] = b[2]; T_ = xy(l, b[2])[1]; s *= 1. if T_[:, 1].min() > 20 and T_[:, 1].max() < H - 20 and T_[:, 0].max() < W - 20 else .1; s *= clip((min(b[1])-1)/8)*.75 + .25*clip(b[0]/100); o['s'] = s
    if s < cur: return dict(o, s=0)
    ch = {}
    for nm in VAR + [x + '-' for x in REM]:
        l3 = rm(l, key(l, nm[:-1])) if nm[-1] == '-' else var(l, nm); w3 = res(l3, X) == 1; lost = float((w & ~w3).sum()/m); new = float((w3 & ~w).sum()/m); ch[nm] = (round(lost, 2), round(new, 2), round(float(w3.any(1).mean()), 2))
        if nm[-1] != '-': s *= .35 + .65*clip((lost + new)/.3)
        else: s *= .25 + .75*clip(lost/.7)
        if s < cur: return dict(o, s=0)
    o['short'] = round(ch['lava'][2]/Lw, 2); s *= .6 + .4*clip((ch['lava'][2]/Lw - 1)/.2); o['ch'] = ch; bad = 0
    for i in range(len(l['planets'])):
        for it in ('gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert'): bad += idle(off(l, ('planets', i), it), 3) > 0
    for nm in VAR: bad += idle(off(l, key(l, nm)), 3) > 0
    o['ibad'] = int(bad); s *= .9**bad; o['s'] = s; return o
def mut(l, r, sc):
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 14))
        if k < 4: q = l['planets'][int(r.integers(len(l['planets'])))]; q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2))
        elif k == 4: q = ab(l, 'sprite'); q['fan'] = round(q['fan'] + N(0, 8*sc), 1)
        elif k == 5: q = l['pulsar'][0]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2)); q['phase'] = round((q['phase'] + N(0, .12*sc)) % 1, 2)
        elif k in (6, 7): q = l['geo'][0]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2)); q['r'] = round(float(np.clip(q['r'] + N(0, 6*sc), 60, 130)), 1); q['phase'] = round((q['phase'] + N(0, .2*sc)) % 4, 2)
        elif k == 8: q = l['refl'][0]; q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2)); q['ang'] = round(q['ang'] + N(0, .08*sc), 3); q['len'] = round(float(np.clip(q['len'] + N(0, 10*sc), 80, 170)))
        elif k == 9: l['vmax'] = float(round(l['vmax'] + N(0, 12*sc))); l['fuel'] = round(float(l['fuel'] + N(0, .04*sc)), 2)
        elif k in (10, 11): q = l['cs']; q['x'] = round(q['x'] + N(0, 10*sc), 1); q['ph'] = round((q['ph'] + N(0, .3*sc)) % 4, 2); l['v0'] = rd(V_(l['v0']) + N(0, 4*sc, 2))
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
    json.dump(pool, open(f't156a_p_{seed}.json', 'w'))
    for o in pool[:int(os.environ.get('SHOW', 4))]: print(o[0], o[2])
