# T152c Stage 133: 강화 TGF·극저온탄 박자 출발 → 밀기 1(극저온탄을 맞는 자리) → 45f 멈춤 + 서리가 늦춰 거대 요정 부채꼴에서 급유
#  → 행성 S → 급유 뒤 밀기 2(용암 곁) → 반사판 → Goal. 빙결탄(원본)은 어긋난 길을 끊음.
# S = [L, a1, N1, g, N2]. python t152c_g.py gen|opt|reg <seed> <secs> [in.json ...] → t152c_p_<seed>.json
import sys, json, time, math, copy, os, numpy as np, t152c_fast as F
W, H = 1600, 756; MF = 900; DL = 1e18; TDL = 1e18; GW = []; FAIL = {}; PER = 240; V_ = np.array; TG, SG, PS, LV = 0, 1, 2, 3
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=60): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1
def tk(l): return int(round(l['fuel']*60))
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def full(l): return l
def go(l, X, maxf=MF, **kw): return F.run(l, *X, maxf=maxf, **kw)
def xy(l, S, maxf=MF): q = go(l, [[s] for s in S], maxf, trace=True); return q, V_([(a[0][0], a[1][0], a[2][0], a[3][0]) for a in q['tr']])
def xyf(l, S):
    o = F.M.SPRITE_FUEL; F.M.SPRITE_FUEL = 0.0
    try: return xy(l, S)[1]
    finally: F.M.SPRITE_FUEL = o
def alive(q, k): return q['res'][0] == 0 or q['fr'][0] > k
def side(T, k, off): h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*V_([-math.sin(h), math.cos(h)]), math.degrees(h)
def near(T, c): return int(np.argmin(np.hypot(*(T[:, :2] - c).T)))
def shell_at(r, T, k, L, d, strong):  # 프레임 k에 T[k]에서 맞도록 탄 하나(포대는 길 옆 d, 사거리는 조금 더)
    h = math.degrees(math.atan2(T[k, 3], T[k, 2])); a_ = h + (180 + r.choice([-1, 1])*r.uniform(5, 120) if strong else r.choice([-1, 1])*r.uniform(50, 130)); p = T[k, :2] + d*u(a_)
    aim = math.degrees(math.atan2(T[k, 1] - p[1], T[k, 0] - p[0])); a = int(round((d - 18)*60/260)); ph = (a + 30 - k - L) % PER
    return dict(kind='freeze', p=rd(p), aim=round(aim, 2), reach=round(d + r.uniform(30, 120), 1), period=PER, phase=round(ph/60, 4), **({'strong': True} if strong else {}))
def ok(l):
    P = [q['p'] for q in l['planets']]; T = [t['p'] for t in l['turret']]; rf = l['refl'][0]['p']; G = l.get('G')
    return all(inb(p, 55) for p in P) and all(inb(t, 25) for t in T) and inb(rf, 50) and all(dist(P[i], P[j]) > 170 for i in range(len(P)) for j in range(i)) \
        and all(dist(t, p) > 90 for t in T for p in P + [rf, l['ship']]) and (len(T) < 2 or dist(T[0], T[1]) > 80) and all(dist(rf, p) > 110 for p in P) \
        and .3 <= l['fuel'] <= .8 and 280 <= l['vmax'] <= 480 and (G is None or (inb(G, 55) and all(dist(G, p) > 100 for p in P) and dist(G, rf) > 70 and all(dist(G, t) > 70 for t in T)))
def st0(r, c):
    U = r.uniform
    l = dict(ship=rd((U(80, 130), U(150, 610))), v0=rd(U(140, 215)*u(U(-28, 28))), wb=(0, 0, W, H), fuel=round(U(.35, .6), 2), margin=160., vmax=float(round(U(300, 440))), planets=[], turret=[], refl=[]); t = tk(l)
    return dict(l=l, S=[int(U(0, PER)), int(U(8, 60)), t + 12, 600, 0])
def st_tg(r, c):
    U = r.uniform; l, S = c['l'], c['S']; b1 = S[1] + S[2]; q, T = xy(l, S); k = int(U(max(3, S[1] - 10), b1 + 10)); cls = int(r.integers(0, 2))
    c_, _ = side(T, min(k, len(T) - 1), r.choice([-1, 1])*(F.M.PLANET[cls][0] + U(60, 125)))
    if not inb(c_, 60): return no('tg0')
    l['planets'].append(dict(p=rd(c_), cls=cls, ab='tgf', strong=True, dir=0.0, phase=0.0))
    for _ in range(8):  # 기본 길의 밀기 1은 잠기지 않는 위상
        l['planets'][0]['phase'] = round(int(r.integers(0, PER))/60, 4); q, T = xy(l, S)
        qn = go(l, [[s] for s in S], b1 + 30, trace=True, jet_on=False); Tn = V_([(a[0][0], a[1][0]) for a in qn['tr']])
        if len(T) > b1 + 25 and len(Tn) > b1 + 25 and np.hypot(*(T[b1 + 25, :2] - Tn[b1 + 25])) < 1: return c
    return no('tg1')
def st_cr(r, c):
    l, S = c['l'], c['S']; q, T = xy(l, S); ks = [k for k in range(S[1] + S[2] + 5, len(T) - 2) if 300 < T[k, 0] < 680 and inb(T[k], 90)]
    if not ks: return no('cr0')
    k = int(r.choice(ks)); l['turret'].append(shell_at(r, T, k, S[0], r.uniform(150, 300), True)); q, T = xy(l, S)
    if not inb(l['turret'][0]['p'], 25) or q['frz_n'][0] != 1 or not alive(q, k + 80) or len(T) < k + 62: return no('cr1')
    c['hk'] = k; return c
def st_sg(r, c):
    U = r.uniform; l, S, hk = c['l'], c['S'], c['hk']; q, T = xy(l, S); k = int(U(hk + 50, min(len(T) - 2, hk + 110))); cls = int(r.integers(0, 3)); sd = r.choice([-1, 1]); p, h = side(T, k, sd*U(110, 150 + 40*cls))
    if not inb(p, 60): return no('sg1')
    l['planets'].append(dict(p=rd(p), cls=cls, ab='sprite', strong=True, fan=round((h - sd*90 + U(-40, 40)) % 360, 1))); q, T = xy(l, S)
    if not alive(q, k + 60) or not 8 < q['sprite_f'][0] < 80: return no('sg2')
    c['sp'] = p; return c
def st_s(r, c):
    U = r.uniform; l, S, p0 = c['l'], c['S'], c['sp']; q, T = xy(l, S); e = near(T, V_(p0)); ks = [k for k in range(e + 20, min(len(T) - 2, e + 150)) if inb(T[k], 70) and dist(T[k], p0) > 150]
    if not ks: return no('s0')
    k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*U(80, 140)); l['planets'].append(dict(p=rd(p), cls=0)); q, T = xy(l, S)
    if not inb(p, 55) or not alive(q, k + 40): return no('s1')
    dd = np.hypot(*(T[:, :2] - V_(p0)).T); ex = int(np.nonzero(dd < 260)[0].max()) if (dd < 260).any() else e; b1 = S[1] + S[2]
    S[3] = max(3, ex + int(U(0, 40)) - b1); S[4] = 90; return c
def st_lv(r, c):
    U = r.uniform; l, S = c['l'], c['S']; a2 = S[1] + S[2] + S[3]; q, T = xy(l, S); ks = [k for k in range(a2, min(len(T) - 2, a2 + 120)) if inb(T[k], 60)]
    if not alive(q, a2 + 60) or not ks: return no('lv0')
    k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*U(95, 165)); l['planets'].append(dict(p=rd(p), cls=int(r.integers(0, 2)), ab='fire', strong=True)); q, T = xy(l, S)
    if not inb(p, 55) or not alive(q, k + 60) or q['peak_heat'][0] < .35: return no('lv1')
    c['lp'] = p; return c
def st_rf(r, c):
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); e = near(T, V_(c['lp'])); ks = [k for k in range(e + 15, min(len(T) - 2, e + 150)) if inb(T[k], 90) and T[k, 0] > 800]
    if not ks: return no('rf0')
    k = int(r.choice(ks)); h = math.degrees(math.atan2(T[k, 3], T[k, 2])); l['refl'] = [dict(p=rd(T[k, :2]), ang=round(math.radians(h + 90 + r.choice([-1, 1])*U(15, 40)), 4), len=round(U(80, 130), 1))]
    q, T = xy(l, S)
    if not alive(q, k + 60) or q['bounces'][0] < 1: return no('rf1')
    c['rk'] = k; return c
def st_fz(r, c):
    l, S, hk, rk = c['l'], c['S'], c['hk'], c['rk']; q, T = xy(l, S); ks = [k for k in range(hk + 50, rk) if inb(T[k], 90)]  # 원본 빙결탄: 길을 가로지르되 기본 길은 안 맞음
    if not ks: return no('fz0')
    k = int(r.choice(ks)); fz = shell_at(r, T, k, S[0], r.uniform(140, 260), False); fz['phase'] = round((fz['phase']*60 + r.choice([-1, 1])*r.uniform(25, 70)) % PER/60, 4); l['turret'].append(fz)
    q, T = xy(l, S)
    if q['frz_n'][0] != 1 or not alive(q, rk + 40): return no('fz1')
    e = len(T) if q['res'][0] == 0 else int(q['fr'][0]); Ts = [xy(l, S[:4] + [0])[1], xy(rm(l, ('turret', 0)), S)[1], xyf(l, S)]
    js = [j for j in range(rk + 25, min(e - 2, rk + 220)) if inb(T[j], 60) and all(np.hypot(*(T0[:, :2] - T[j, :2]).T).min() > 95 for T0 in Ts)]
    if not js: return no('G')
    d_ = np.arange(-9, 10, 3); dg = np.arange(-12, 13, 3); P = V_([(S[0] + a, S[1] + b, S[2], S[3] - b + g_, S[4]) for a in d_ for b in d_ for g_ in dg]).T
    def mind(l_, P, nf=False):
        o_ = F.M.SPRITE_FUEL
        if nf: F.M.SPRITE_FUEL = 0.0
        try: qq = go(l_, list(P), trace=True)
        finally: F.M.SPRITE_FUEL = o_
        x = V_([t_[0] for t_ in qq['tr']]); y = V_([t_[1] for t_ in qq['tr']]); fr = np.arange(len(x))[:, None]; x = np.where(fr < np.where(qq['res'] > 0, qq['fr'], 9999)[None], x, 1e9)
        return V_([(np.hypot(x - T[j, 0], y - T[j, 1]).min(0) < 26).mean() for j in js])
    P0 = P.copy(); P0[4] = 0; P1 = P.copy(); P1[1] = 0; P1[2] = 2*tk(l); P1[4] = 0
    g0 = mind(l, P); bad = np.max([mind(l, P0), mind(rm(l, ('turret', 0)), P), mind(l, P, True), mind(l, P1)], 0); v = g0 - 4*bad; j = int(np.argmax(v))
    GW.append((round(float(g0.max()), 2), round(float(g0[j]), 2), round(float(bad[j]), 2)))
    if g0[j] < .08 or bad[j] > .06: return no('Gw')
    l['G'] = rd(T[js[j], :2]); c['gc'] = g0[j]
    return c if ok(l) else no('ok')
STG = [(st_tg, 6), (st_cr, 8), (st_sg, 10), (st_s, 8), (st_lv, 8), (st_rf, 4), (st_fz, 3)]
def gen(r, c=None, i=0):
    global TDL
    if c is None: c = st0(r, None); TDL = time.time() + 30
    if i == len(STG): return c['l'], c['S']
    f, n = STG[i]
    for _ in range(n):
        if time.time() > min(DL, TDL): return None
        x = f(r, copy.deepcopy(c))
        if x:
            y = gen(r, x, i + 1)
            if y: return y
def samples(l, S, n=9600, seed=7, nL=48):
    r = np.random.default_rng(seed); Ls = np.arange(nL)*PER//nL; m = n//nL; t = tk(l); I = lambda a, b: r.integers(max(0, int(a)), max(1, int(b)), m); h = m//2
    return Ls, np.r_[I(S[1]-45, S[1]+50)[:h], I(0, 150)[h:]], np.full(m, t + 12), np.r_[I(S[3]-50, S[3]+60)[:h], I(0, 300)[h:]], np.full(m, 90)
def fl_(X): return [np.repeat(X[0], len(X[1]))] + [np.tile(x, len(X[0])) for x in X[1:]]
def res(l, X, key='res', **kw): return go(l, fl_(X), **kw)[key].reshape(len(X[0]), -1)
def z(X, i): X = list(X); X[i] = X[i]*0; return X
def nofuel(l, X, key='res'):
    o = F.M.SPRITE_FUEL; F.M.SPRITE_FUEL = 0.0
    try: return res(l, X, key)
    finally: F.M.SPRITE_FUEL = o
def off(l, k, it='ability_off'):
    l = copy.deepcopy(l); l[k[0]][k[1]]['item'] = it; return l
def rm(l, k): l = copy.deepcopy(l); l[k[0]].pop(k[1]); return l
VAR = [('cryo', ('turret', 0)), ('frz', ('turret', 1)), ('sprite', ('planets', SG)), ('lava', ('planets', LV)), ('tgf', ('planets', TG))]
REM = [('cryo-', ('turret', 0)), ('S-', ('planets', PS)), ('refl-', ('refl', 0))]
def idle(l, step=1): return int((go(l, (np.arange(0, PER, step), 0, 0, 0, 0), 1400)['res'] == 1).sum())
BD = np.arange(-9, 10); KI = [x.ravel() for x in np.meshgrid(range(5), range(19), indexing='ij')]
def bands(l, S, got=False):  # 뒤 조작은 절대 프레임 고정(robust와 같게)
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
    t = tk(l); a = np.arange(0, 300, 4); return float((res(l, [np.arange(0, PER, 8), a, a*0 + 2*t, a*0, a*0]) == 1).any(1).mean())
def wide(l, n=320, seed=3):
    r_ = np.random.default_rng(seed); I = lambda a, b: r_.integers(a, b, n); t = tk(l); return [np.arange(2, PER, 6), I(0, 160), np.full(n, t + 12), I(0, 300), np.full(n, 90)]
def score(l, S, cur=0., n=9600):
    X = samples(l, S, n); q = go(l, fl_(X)); w = (q['res'] == 1).reshape(len(X[0]), -1); m = int(w.sum())
    if m < 12: return dict(s=m*1e-6, n=m)
    A = w.any(1); Lw = float(A.mean()); dens = float(m/A.sum()/w.shape[1]); s = min(1., (dens/.03)**.7)*clip(Lw/.15)*max(.05, 1 - 6*max(0, Lw - .27)); o = dict(n=m, Lw=round(Lw, 3), dens=round(dens, 4))
    if s < cur: return dict(o, s=0)
    Y = wide(l); m_ = max(20, int((res(l, Y) == 1).sum())); dr = [float((res(l, z(Y, i)) == 1).sum()/m_) for i in (2, 4)] + [float((nofuel(l, Y) == 1).sum()/m_)]; o['drop'] = [m_] + [round(x, 3) for x in dr]
    for x in dr: s *= max(.03, 1 - 2.5*x)**2
    if s < cur: return dict(o, s=0)
    il = idle(l); h = hold(l); o['idle'] = il; o['hold'] = round(h, 2); s *= (.2 if il else 1)*max(.03, 1 - 3.5*h)
    if s < cur: return dict(o, s=0)
    us = q['used'].reshape(w.shape); w2 = w & (us <= .95)
    if w2.sum() < 8: s *= .5; w2 = w
    b = pick(l, wins(X, w2))[0]; o['band'] = b[1]; o['sol'] = b[2]; T_ = xy(l, b[2])[1]; s *= 1. if T_[:, 1].min() > 20 and T_[:, 1].max() < H - 20 and T_[:, 0].max() < W - 20 else .1; s *= clip((min(b[1])-2)/7)**1.5*.85 + .15*clip(b[0]/100); o['s'] = s
    if s < cur: return dict(o, s=0)
    ch = {}
    for nm, k in VAR + REM:
        w3 = res(rm(l, k) if nm[-1] == '-' else off(l, k), X) == 1; lost = float((w & ~w3).sum()/m); new = float((w3 & ~w).sum()/m); ch[nm] = (round(lost, 2), round(new, 2), round(float(w3.any(1).mean()), 2)); g = clip((lost + new)/.3)
        s *= (.1 + .9*clip((lost + new)/.5)) if nm in ('cryo', 'cryo-', 'sprite', 'lava', 'tgf') else .4 + .6*g
        if s < cur: return dict(o, s=0)
    o['ch'] = ch; bad = 0
    for k in [('planets', i) for i in range(4)]:
        for it in ('gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert'): bad += idle(off(l, k, it), 2) > 0
    for _, k in VAR: bad += idle(off(l, k), 2) > 0
    o['ibad'] = int(bad); s *= .85**bad; o['s'] = s; return o
def mut(l, r, sc):
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 12))
        if k < 4:
            q = l['planets'][k]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2))
            if 'fan' in q: q['fan'] = round((q['fan'] + N(0, 8*sc)) % 360, 1)
        elif k == 4: q = l['refl'][0]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2)); q['ang'] = round(q['ang'] + N(0, .1*sc), 4); q['len'] = round(float(np.clip(q['len'] + N(0, 8*sc), 70, 150)), 1)
        elif k in (5, 6): q = l['turret'][k - 5]; q['phase'] = round((q['phase'] + N(0, .15*sc)) % 4, 4)
        elif k == 7: q = l['planets'][TG]; q['phase'] = round((q['phase'] + N(0, .3*sc)) % 4, 4)
        elif k == 8: q = l['turret'][int(r.integers(2))]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2)); q['aim'] = round(q['aim'] + N(0, 3*sc), 2)
        elif k == 9: l['vmax'] = float(round(l['vmax'] + N(0, 12*sc))); l['fuel'] = round(float(l['fuel'] + N(0, .03*sc)), 2)
        elif k == 10: l['v0'] = rd(V_(l['v0']) + N(0, 4*sc, 2))
        else: l['G'] = rd(V_(l['G']) + N(0, 14*sc, 2))
    return l
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); DL = t0 + secs; K = int(os.environ.get('TOP', 6)); ng = it = 0
    if md == 'gen':
        C = []
        while time.time() - t0 < secs:
            ng += 1; x = gen(r)
            if not x: continue
            l, S = x; it += 1; o = score(l, S); C.append((o, l, o.get('sol', S))); print(len(C), round(o['s'], 5), o.get('Lw'), o.get('band'), round(time.time()-t0), flush=True)
        C.sort(key=lambda o: -o[0]['s']); pool = C[:K]; print('gen', ng, 'built', it, FAIL, round(time.time()-t0)); print('GW', sorted(GW)[-15:])
    else:
        pool = sorted([(score(l, S), l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))[:K]], key=lambda o: -o[0]['s'])[:K]; print([round(o[0]['s'], 4) for o in pool], round(time.time()-t0), flush=True)
        while time.time() - t0 < secs:
            i = int(r.integers(len(pool))); o, l, S = pool[i]; l2 = mut(l, r, r.choice([.3, 1, 2])); it += 1
            if not ok(l2): continue
            o2 = score(l2, S, o['s'])
            if o2['s'] > o['s']: pool[i] = (o2, l2, o2.get('sol', S))
        pool.sort(key=lambda o: -o[0]['s']); print('it', it)
    json.dump(pool, open(f't152c_p_{seed}.json', 'w'))
    for o in pool[:int(os.environ.get('SHOW', 4))]: print(o[0], o[2])
