# T147g Stage 127 퍼즐: 원본 마그네타 링 틈 → 거대 플레어 마그네타 꺾임 + 탈출 밀기(a1, N1) → 은하수 길 → 봉인탄 피해 출구 밀기(d3, N3) → 태양풍 띠·자기장 행성·행성 S → Goal.
# 해법 S = [L, a1, N1, g1, N2, d3, N3] (d3 = 길 출구 뒤 프레임, g1·N2 = 0 고정 — 세 번 밀기 시험 때 쓰던 칸). python t147g_g.py <seed> <secs> [in.json ...] → t147g_g_<seed>.json
import sys, json, time, math, copy, os, numpy as np, t147g_fast as F
W, H = 1680, 756; MF = 900; FAIL = {}; M0, FL, MG, PS = 0, 1, 2, 3; V_ = np.array
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=60): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1
def tk(l): return int(round(l['fuel']*60))
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def go(l, X, maxf=MF, **kw):  # 길 출구를 먼저 재고 밀기 3을 그 뒤에(d3)
    X = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, int)) for x in X])]; L, a, n, g, m, d, k = X
    if not l.get('rail'): return F.run(l, L, a, n, g, m, a+n+g+m+d, k, maxf=maxf, **kw), a+n+g+m+d
    ex = F.run(l, L, a, n, g, m, 5000, 0, maxf=maxf, **{k_: v for k_, v in kw.items() if k_ != 'trace'})['exit_f']; A3 = np.where(ex >= 0, ex + 1, a+n+g+m) + d
    return F.run(l, L, a, n, g, m, A3, k, maxf=maxf, **kw), A3
def xy(l, S, maxf=MF):
    q, A3 = go(l, S, maxf, trace=True); return q, np.array([(a[0][0], a[1][0], a[2][0], a[3][0]) for a in q['tr']])
def side(T, k, off):
    h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*np.array([-math.sin(h), math.cos(h)]), math.degrees(h)
def alive(q): return q['res'][0] not in (2, 8)
def near(T, c): return int(np.argmin(np.hypot(*(T[:, :2] - c).T)))
def poly(l): return F.M.rail_poly(l['rail'][0]['pts'])[0][::4]
def st0(r, c):
    U = r.uniform; l = dict(ship=rd((U(80, 130), U(150, 610))), v0=rd(U(150, 215)*u(U(-28, 28))), wb=(0, 0, W, H), fuel=round(U(.5, .8), 2), margin=160., vmax=float(round(U(320, 430))), planets=[], turret=[], wind=[], rail=[]); t = tk(l)
    return l, [int(U(0, 900)), 0, 0, 0, 0, 0, 0], 0
def st_m0(r, c):
    l, S, e = c; U = r.uniform; _, T = xy(l, S); k = int(np.argmin(abs(T[:, 0] - U(250, 380)))); p, h = side(T, k, r.choice([-1, 1])*U(105, 180))
    if not inb(p, 50): return no('m0')
    l['planets'].append(dict(p=rd(p), cls=0, ab='magnetar', spin=int(r.choice([-1, 1])), phase=0.0)); q, T = xy(l, S, 260)
    return (l, S, k) if alive(q) else no('m0x')
def st_fl(r, c):
    l, S, e = c; U = r.uniform; _, T = xy(l, S, 500); ks = [k for k in range(e, len(T)-2) if 520 < T[k, 0] < 780 and inb(T[k], 90) and k > S[1] + S[2] + 10]
    if not ks: return no('fl0')
    k = ks[r.integers(len(ks))]; p, h = side(T, k, r.choice([-1, 1])*U(45, 125))
    if not inb(p, 80) or dist(p, l['planets'][M0]['p']) < 215: return no('fl1')
    cls = int(r.integers(1, 3)); l['planets'].append(dict(p=rd(p), cls=cls, ab='magnetar', strong=True, spin=int(r.choice([-1, 1])), phase=round(U(0, 15), 2)))
    q, T = xy(l, S, 520); d = np.hypot(*(T[:, :2] - p).T); e = int(np.argmin(d))
    if not alive(q) or not 12 < q['mgr_f'][0] < 90 or d[e] < F.M.PLANET[cls][0] + 14: return no('fl2')
    S[1] = max(5, e + int(U(-50, 40))); S[2] = int(U(.3, .6)*tk(l)); return l, S, e
def rail(p, h, r):
    U = r.uniform; P = [V_(p)]; h2 = h + U(-35, 35)
    for i in range(int(r.integers(2, 4))): h2 += U(-50, 50); P.append(P[-1] + U(120, 180)*u(h2))
    return [rd(q) for q in P]
def st_rl(r, c):
    l, S, e = c; U = r.uniform; fl = l['planets'][FL]['p']; q, T = xy(l, S, 700); a = sum(S[1:5]); ks = [k for k in range(max(a, e + 25), min(len(T)-2, e + 200)) if inb(T[k], 60) and 165 < dist(T[k], fl)]
    if not alive(q) or not ks: return no('rl0')
    k = ks[r.integers(len(ks))]; l['rail'] = [dict(pts=rail(T[k, :2], math.degrees(math.atan2(T[k, 3], T[k, 2])), r))]; P = poly(l)
    if not all(inb(p, 60) for p in P) or P[-1][0] > 1330 or min(dist(p, z['p']) for p in P for z in l['planets']) < 85: return no('rl1')
    q, T = xy(l, S, 800)
    if q['exit_f'][0] < 0: return no('rl2')
    if go(l, S[:4] + [0, 0, 0], 800)[0]['exit_f'][0] >= 0: return no('rl3')  # 밀기 2 없으면 길을 놓쳐야
    return l, S, int(q['exit_f'][0])
def st_wm(r, c):  # 출구 뒤: 밀기 3 + 태양풍 띠 + 자기장 행성
    l, S, e = c; U = r.uniform; S[5] = int(U(5, 50)); S[6] = int(U(.2, .4)*tk(l)); q, T = xy(l, S); ks = [k for k in range(e + 20, min(len(T)-2, e + 130)) if inb(T[k], 70)]
    if not ks: return no('w0')
    k = ks[r.integers(len(ks))]; h = math.degrees(math.atan2(T[k, 3], T[k, 2])); l['wind'] = [dict(p=rd(T[k, :2]), size=(round(U(170, 280)), round(U(100, 150))), ang=round(h + r.choice([-1, 1])*U(40, 130), 1), acc=120.0, strong=True)]
    q, T = xy(l, S); ks = [k for k in range(e + 45, min(len(T)-2, e + 200)) if inb(T[k], 60)]
    if not ks: return no('mg0')
    k = ks[r.integers(len(ks))]; p, h = side(T, k, r.choice([-1, 1])*U(75, 150)); l['planets'].append(dict(p=rd(p), cls=int(r.integers(0, 2)), ab='mag', spin=int(r.choice([-1, 1]))))
    if not inb(p, 55) or min(dist(p, z['p']) for z in l['planets'][:2]) < 250 or min(dist(p, z) for z in poly(l)) < 85: return no('mg1')
    q, T = xy(l, S)
    return (l, S, near(T, p)) if alive(q) else no('mg2')
def st_ps(r, c):
    l, S, e = c; U = r.uniform; q, T = xy(l, S); ks = [k for k in range(e + 5, min(len(T)-2, e + 170)) if inb(T[k], 60)]
    if not ks: return no('ps0')
    k = ks[r.integers(len(ks))]; p, h = side(T, k, r.choice([-1, 1])*U(75, 150)); l['planets'].append(dict(p=rd(p), cls=0))
    q, T = xy(l, S)
    if not alive(q): return no('ps1')
    e = near(T, p); ks = [k for k in range(e + 10, min(len(T)-2, e + 170)) if inb(T[k], 55) and min(dist(T[k], z['p']) for z in l['planets']) > 99]
    if not ks: return no('goal')
    T0 = xy(l, S[:6] + [0])[1][:, :2]; ks = [k for k in ks if np.hypot(*(T0 - T[k, :2]).T).min() > 60]  # 밀기 3 없으면 Goal을 놓쳐야
    if not ks: return no('n3')
    l['G'] = rd(T[ks[r.integers(len(ks))], :2]); ex = int(q['exit_f'][0])
    for _ in range(12):
        k = min(ex + int(U(0, 70)), len(T)-2); tp, h = side(T, k, r.choice([-1, 1])*U(130, 330)); to = T[k, :2] - tp
        l['turret'] = [dict(p=rd(tp), kind='shell', aim=round(math.degrees(math.atan2(to[1], to[0])) + U(-20, 20), 1), reach=round(U(300, 520)), period=int(r.choice([150, 180])), phase=round(U(0, 3), 2))]
        if ok(l): return l, S, e
    return no('ok')
STG = [(st_m0, 5), (st_fl, 14), (st_rl, 14), (st_wm, 16), (st_ps, 16)]
def gen(r, c=None, i=0):
    if c is None: c = st0(r, None)
    if i == len(STG): return c[0], c[1]
    f, n = STG[i]
    for _ in range(n):
        x = f(r, copy.deepcopy(c))
        if x:
            y = gen(r, x, i+1)
            if y: return y
def seg(p, a, b):
    p, a, b = V_(p), V_(a), V_(b); t = np.clip(((p-a)@(b-a))/((b-a)@(b-a)), 0, 1); return float(np.hypot(*(p-a-t*(b-a))))
def ZN(p): return F.M.PLANET[p['cls']][0] + (60 if p['ab'] == 'magnetar' else 90)
def ok(l):
    P = l['planets']; p = [z['p'] for z in P]; t = l['turret'][0]; R = poly(l); w = l['wind'][0]; c = V_(w['p']); a = u(w['ang']); b = V_([-a[1], a[0]])
    cor = [c + i*a*w['size'][0]/2 + j*b*w['size'][1]/2 for i in (-1, 1) for j in (-1, 1)]; e = V_(t['p']) + u(t['aim'])*t['reach']
    return all(inb(z, 48) for z in p) and inb(l['G'], 48) and inb(t['p'], 26) and l['ship'][0] > 70 and all(inb(z, 45) for z in R) and inb(e, 5) and all(inb(z, 5) for z in cor) \
        and all(dist(p[i], p[j]) > ZN(P[i]) + ZN(P[j]) + 6 for i in range(3) for j in range(i)) and all(dist(p[PS], z) > 150 for z in p[:3]) and all(dist(l['G'], z) > 98 for z in p) \
        and all(dist(t['p'], z) > 95 for z in p + [l['ship']]) and dist(t['p'], l['G']) > 70 and min(dist(t['p'], z) for z in R) > 50 and min(dist(z, y) for z in R for y in p) > 80 and all(seg(z, t['p'], e) > F.M.PLANET[P[i]['cls']][0] + 14 for i, z in enumerate(p)) \
        and .45 <= l['fuel'] <= .95 and 290 <= l['vmax'] <= 460 and (t['reach'] - 18)/260*60 + 30 < t['period'] and dist(l['ship'], p[0]) > 120 and dist(R[-1], l['G']) > 230
def samples(l, S, n=14400, seed=7, step=25):
    r = np.random.default_rng(seed); Ls = np.arange(0, 900, step); m = n//len(Ls); t = tk(l); I = lambda a, b: r.integers(max(0, int(a)), max(1, int(b)), m)
    return Ls, I(S[1]-60, S[1]+61), I(3, t + 1), I(0, 1), I(0, 1), I(S[5]-45, S[5]+61), I(3, t + 1)
def run(l, X, maxf=MF, **kw): return go(l, [np.repeat(X[0], len(X[1]))] + [np.tile(x, len(X[0])) for x in X[1:]], maxf, **kw)[0]
def res(l, X, key='res', maxf=MF, **kw): return run(l, X, maxf, **kw)[key].reshape(len(X[0]), -1)
def drop(l, X, i, maxf=MF): X = list(X); X[2*i] = np.zeros_like(X[2*i]); return res(l, X, maxf=maxf) == 1  # 밀기 i(1~3)를 빼고 이기나
def g_ride(l, X): X = list(X); X[2] = X[2]*0; X[6] = X[6]*0; return res(l, X, 'exit_f') >= 0
def idle(l, step=1): return int((F.run(l, np.arange(0, 900, step), 0, 0, 0, 0, 0, 0, maxf=1500)['res'] == 1).sum())
def off(l, k, i=0, it='ability_off'): l = copy.deepcopy(l); l[k][i]['item'] = it; return l
VAR = [('fl', 'planets', FL), ('m0', 'planets', M0), ('mg', 'planets', MG), ('S', 'planets', PS), ('wind', 'wind', 0), ('shell', 'turret', 0)]
def variants(l): return {n: off(l, k, i, 'gravity_off' if n == 'S' else 'ability_off') for n, k, i in VAR}
ITEMS = ('ability_off', 'gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert')
def idle_items(l, step=6):
    o = {}
    for k, i, n in [('planets', j, n) for j, n in enumerate(('m0', 'fl', 'mg', 'S'))] + [('wind', 0, 'wind'), ('turret', 0, 'shell')]:
        for it in ITEMS[:1 if k != 'planets' else 5]:
            if n == 'S' and it == 'ability_off': continue
            c = idle(off(l, k, i, it), step)
            if c: o[n + ':' + it] = c
    return o
BD = np.arange(-9, 10); KI = [x.ravel() for x in np.meshgrid(range(7), range(19), indexing='ij')]
def absS(l, S, maxf=MF): return [int(x) for x in S[:5]] + [int(go(l, S, maxf)[1][0]), int(S[6])]
def bands(l, S, maxf=MF, got=False):  # 조작 하나만 ±9f, 나머지는 절대 프레임으로 고정(robust와 같게)
    V = absS(l, S, maxf); k, i = KI; P = np.tile(V_(V), (len(k), 1)); P[np.arange(len(k)), k] += BD[i]; mv = ((k == 1) | (k == 2)) & (V[4] > 0); P[mv, 3] = sum(V[1:4]) - P[mv, 1] - P[mv, 2]
    bad = (P[:, 1:] < 0).any(1); P[:, 1:] = np.maximum(P[:, 1:], 0); q = F.run(l, *P.T, maxf=maxf); out = []
    for h in ((q['res'] == 1) & (q['got'] if got else True) & ~bad).reshape(7, 19):
        if not h[9]: out.append(0); continue
        a = b = 9
        while a > 0 and h[a-1]: a -= 1
        while b < 18 and h[b+1]: b += 1
        out.append(b-a+1)
    out[3] = out[4] = 19; return out
def clip(x): return max(0., min(1., x))
def wins(X, w): i, j = np.where(w); return np.stack([X[0][i]] + [x[j] for x in X[1:]], 1)
def pick(l, V, k=24, m=300, **kw):  # 둘레에 이긴 표본이 많은 것부터 띠를 재서 가장 넓은 해법
    sc = V_([(np.abs(V - v) <= (50, 9, 6, 9, 6, 9, 6)).all(1).sum() for v in V[:m]]); B = [(sum(min(x, 10) for x in b) + 4*min(min(b), 9), b, V[q].tolist()) for q in np.argsort(-sc)[:k] for b in [bands(l, V[q].tolist(), **kw)]]; return sorted(B, reverse=True)
def score(l, S, cur=0., n=10800):
    X = samples(l, S, n); q = run(l, X); w = (q['res'] == 1).reshape(len(X[0]), -1); rode = (q['exit_f'] >= 0).reshape(w.shape); m = int(w.sum())
    if m < 12: return dict(s=m*1e-6, n=m)
    A = w.any(1); Lw = float(A.mean()); dens = float(m/A.sum()/w.shape[1]); by = float((w & ~rode).sum()/m); idl = idle(l, 5); dr = [float((drop(l, X, i).any(1) & A).sum()/A.sum()) for i in (1, 3)]
    o = dict(n=m, Lw=round(Lw, 3), dens=round(dens, 4), by=round(by, 2), drop=[round(x, 2) for x in dr], idle=idl)
    s = min(1., (dens/.03)**.7)*clip(Lw/.2)*max(.05, 1-4*max(0, Lw-.38))*(1-.8*by)*(1 if idl == 0 else .3)
    nr = float((g_ride(l, X).any(1) & A).sum()/A.sum()); o['nr'] = round(nr, 2); s *= 1-.95*nr  # 탈출 밀기 없이도 길에 드는 출발
    for x in dr: s *= 1-.88*x
    o['s'] = s
    if s < cur: return dict(o, s=0)
    V = wins(X, w); V = V[V[:, 2] + V[:, 6] <= .94*tk(l)]  # 탱크를 남기는 해법만
    if len(V) < 3: return dict(o, s=s*.02)
    b = pick(l, V, 30, 400)[0]; o['band'] = b[1]; o['sol'] = b[2]; s *= clip((min(b[1])-1)/9)*.75 + .25*clip(b[0]/106); tc = float(np.hypot(*(xy(l, b[2])[1][:, :2] - l['turret'][0]['p']).T).min()); o['tc'] = round(tc); s *= clip((tc - 18)/30); o['s'] = s
    if s*1.2 < cur: return dict(o, s=0)
    ch = {}
    for nm, l2 in variants(l).items():
        w2 = res(l2, X) == 1; lost = float((w & ~w2).sum()/m); new = float((w2 & ~w).sum()/m); ch[nm] = (round(lost, 2), round(new, 2), round(float(w2.any(1).mean()), 2))
        if nm == 'fl': f = .15+.85*clip(new/.35)
        elif nm in ('shell', 'm0'): f = .4+.6*clip((lost+new)/.35)
        else: f = .4+.6*clip((lost+.4*new)/.3)
        s *= f
        if s*1.2 < cur: return dict(o, s=0)
    o['ch'] = ch; ii = idle_items(l, 12); o['ii'] = ii; s *= .8**len(ii); o['s'] = s; return o
def mut(l, S, r, sc):
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 15))
        if k < 5: q = l['planets'][k % 4]; q['p'] = rd(V_(q['p']) + N(0, 9*sc, 2))
        elif k == 5: q = l['planets'][FL]; q['phase'] = round((q['phase'] + N(0, 1.2*sc)) % 15, 2)
        elif k == 6: q = l['planets'][M0]; q['phase'] = round((q['phase'] + N(0, .5*sc)) % 5, 2)
        elif k == 7: l['G'] = rd(V_(l['G']) + N(0, 14*sc, 2))
        elif k == 8: l['vmax'] = float(round(l['vmax'] + N(0, 12*sc)))
        elif k == 9: l['v0'] = rd(V_(l['v0']) + N(0, 5*sc, 2))
        elif k == 10: l['fuel'] = round(float(l['fuel'] + N(0, .05*sc)), 2)
        elif k == 11: P = l['rail'][0]['pts']; i = int(r.integers(len(P))); P[i] = rd(V_(P[i]) + N(0, 10*sc, 2))
        elif k == 12: q = l['turret'][0]; q['p'] = rd(V_(q['p']) + N(0, 14*sc, 2)); q['aim'] = round(q['aim'] + N(0, 5*sc), 1); q['phase'] = round((q['phase'] + N(0, .4*sc)) % 3, 2); q['reach'] = round(q['reach'] + N(0, 20*sc))
        elif k == 13: q = l['wind'][0]; q['p'] = rd(V_(q['p']) + N(0, 14*sc, 2)); q['ang'] = round(q['ang'] + N(0, 9*sc), 1)
        else: q = l['planets'][int(r.integers(1, 3))]; q['cls'] = int(r.integers(0, 3))
    return l
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); ng = nok = 0; K = int(os.environ.get('TOP', 6))
    if len(sys.argv) > 3: pool = sorted([(score(l, S), l, S) for f in sys.argv[3:] for o, l, S in json.load(open(f))[:K]], key=lambda o: -o[0]['s'])[:K]
    else:
        C = []
        while time.time() - t0 < secs*.6:
            ng += 1; x = gen(r)
            if x: nok += 1; C.append((score(*x),) + x)
        C.sort(key=lambda o: -o[0]['s']); pool = C[:K]; print('gen', ng, 'ok', nok, FAIL, 'nonzero', sum(o[0]['s'] > 1e-3 for o in C))
    print([round(o[0]['s'], 4) for o in pool], round(time.time()-t0), flush=True); it = 0
    while pool and time.time() - t0 < secs:
        i = int(r.integers(len(pool))); o, l, S = pool[i]; l2 = mut(l, S, r, r.choice([.3, 1, 2]))
        if not ok(l2): continue
        o2 = score(l2, S, o['s']); it += 1
        if o2['s'] > o['s']: pool[i] = (o2, l2, o2.get('sol', S))
    pool.sort(key=lambda o: -o[0]['s']); json.dump(pool, open(f't147g_g_{seed}.json', 'w')); print('it', it)
    for o in pool[:6]: print({k: v for k, v in o[0].items()})
