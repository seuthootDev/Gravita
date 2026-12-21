# T147f Stage 126 퍼즐: 혜성 줄 × 레이저 → 밀기 1 → 거대 요정 부채꼴 → 밀기 2 → 용암 가장자리 → 원본 요정 → 밀리초 펄서 → 행성 M → Goal.
# gen: 기준 궤적을 앞으로 돌리며 요소를 붙임. score: 5차원 표본(L,a1,N1,g,N2) + 끔 비교 + 조작 띠. python t147f_g.py <seed> <secs> [in.json] → t147f_g_<seed>.json
import sys, json, time, math, copy, os, numpy as np, t147f_fast as F
W, H = 1600, 756; MF = 860; FAIL = {}; GS, LV, SP, PM = 0, 1, 2, 3
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=60, w=W): return m < p[0] < w - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1
def tk(l): return int(round(l['fuel']*60))
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def full(l):  # 혜성 흐름(x 가운데, 기울기, 방향, 위상) → 혜성 셋(12초 주기, 4초 간격, 시작·끝 맵 밖)
    l = dict(l); c = l['cs']; T = 12.0; a = math.radians(c['tilt']); d = np.array([math.sin(a), math.cos(a)])*c['up']; Lh = (H/2 + 172)/math.cos(a)
    p = np.array([c['x'], H/2]) - d*Lh; v = d*2*Lh/T
    l['comet'] = [dict(p=tuple(np.round(p, 2).tolist()), v=tuple(np.round(v, 3).tolist()), phase=round(c['ph'] + 4*k, 3), period=T, **({'item': c['item']} if c.get('item') else {})) for k in range(3)]
    return l
def xy(l, S, maxf=MF, haz=True):
    if haz: l = full(l)
    q = F.run(l, *[[s] for s in S], maxf=maxf, trace=True); return q, np.array([(a[0][0], a[1][0], a[2][0], a[3][0]) for a in q['tr']])
def side(T, k, off):
    h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*np.array([-math.sin(h), math.cos(h)]), math.degrees(h)
def st0(r, c):
    U = r.uniform; v = U(140, 215); a = U(-28, 28)
    l = dict(ship=rd((U(80, 130), U(150, 610))), v0=rd(v*u(a)), wb=(0, 0, W, H), fuel=round(U(.38, .6), 2), margin=160., vmax=float(round(U(300, 440))), planets=[], pulsar=[], turret=[]); t = tk(l)
    return l, [0, int(U(8, 70)), int(U(.6, .97)*t), 0, 0], 0
def st_gs(r, c):
    l, S, e = c; U = r.uniform; _, T = xy(l, S, haz=False); ks = [k for k in range(60, len(T)-2) if 430 < T[k, 0] < 660 and inb(T[k], 70)]
    if not ks: return no('gs0')
    k = ks[r.integers(len(ks))]; sd = r.choice([-1, 1]); cls = int(r.integers(0, 3)); c, h = side(T, k, sd*U(110, 150 + 40*cls))
    if not inb(c, 60): return no('gs1')
    l['planets'].append(dict(p=rd(c), cls=cls, ab='sprite', strong=True, fan=round((h - sd*90 + U(-60, 60)) % 360, 1)))
    q, T = xy(l, S, haz=False)
    if q['res'][0] in (2, 8) or not 16 < q['sprite_f'][0] < 62: return no('gs2')
    d = np.hypot(*(T[:, :2] - c).T); e = int(np.argmin(d)); A2 = e + int(U(-10, 50))
    if d[e] < 72 or A2 < S[1] + S[2] + 5: return no('gs3')
    S[3] = A2 - S[1] - S[2]; S[4] = int(U(10, 22)); return l, S, e
def st_lv(r, c):
    l, S, e = c; U = r.uniform; g = l['planets'][GS]['p']; q, T = xy(l, S, haz=False)
    ks = [k for k in range(e + 20, min(len(T)-2, e + 170)) if inb(T[k], 60) and dist(T[k], g) > 150]
    if q['res'][0] in (2, 8) or not ks: return no('lv0')
    k = ks[r.integers(len(ks))]; p, h = side(T, k, r.choice([-1, 1])*U(95, 165)); l['planets'].append(dict(p=rd(p), cls=int(r.integers(0, 2)), ab='fire', strong=True))
    if not inb(p, 50) or dist(p, g) < 220: return no('lv1')
    q, T = xy(l, S, haz=False)
    if q['res'][0] in (2, 8) or q['peak_heat'][0] < .5: return no('lv2')
    return l, S, int(np.argmin(np.hypot(*(T[:, :2] - p).T)))
def st_sp(r, c):
    l, S, e = c; U = r.uniform; P = [q['p'] for q in l['planets']]; q, T = xy(l, S, haz=False)
    ks = [k for k in range(e + 20, min(len(T)-2, e + 220)) if inb(T[k], 60) and dist(T[k], P[LV]) > 130]
    if not ks: return no('sp0')
    k = ks[r.integers(len(ks))]; sd = r.choice([-1, 1]); c2, h = side(T, k, sd*U(95, 175)); l['planets'].append(dict(p=rd(c2), cls=int(r.integers(0, 2)), ab='sprite', fan=round((h - sd*90 + U(-40, 40)) % 360, 1)))
    if not inb(c2, 50) or dist(c2, P[LV]) < 180 or dist(c2, P[GS]) < 262: return no('sp1')
    q, T = xy(l, S, haz=False)
    if q['res'][0] in (2, 8): return no('sp2')
    return l, S, int(np.argmin(np.hypot(*(T[:, :2] - c2).T)))
def st_pm(r, c):
    l, S, e = c; U = r.uniform; P = [q['p'] for q in l['planets']]; q, T = xy(l, S, haz=False)
    ks = [k for k in range(e + 20, min(len(T)-2, e + 220)) if inb(T[k], 60) and dist(T[k], P[SP]) > 130]
    if not ks: return no('pm0')
    k = ks[r.integers(len(ks))]; p3, h = side(T, k, r.choice([-1, 1])*U(85, 160)); l['planets'].append(dict(p=rd(p3), cls=1)); P.append(p3)
    if not inb(p3, 50) or min(dist(p3, p) for p in P[:3]) < 180: return no('pm1')
    for _ in range(8):
        k2 = min(int(U(e, k + 40)), len(T)-2); pp, h = side(T, k2, r.choice([-1, 1])*U(110, 220))
        if inb(pp, 45) and min(dist(pp, p) for p in P) > 128: break
    else: return no('pu')
    l['pulsar'] = [dict(p=rd(pp), on=1.0, off=1.0, phase=round(U(0, 1), 2), strong=True)]
    q, T = xy(l, S, haz=False)
    if q['res'][0] in (2, 8): return no('pm2')
    e = int(np.argmin(np.hypot(*(T[:, :2] - p3).T))); ks = [k for k in range(e + 10, min(len(T)-2, e + 160)) if inb(T[k], 55) and min(dist(T[k], p) for p in P + [pp]) > 99]
    if not ks: return no('goal')
    l['G'] = rd(T[ks[r.integers(len(ks))], :2])
    l['cs'] = dict(x=round(U(210, 330), 1), tilt=round(U(-14, 14), 1), up=int(r.choice([-1, 1])), ph=round(U(0, 4), 2))
    k = int(np.argmin(abs(T[:, 0] - U(300, 430)))); tp, h = side(T, k, r.choice([-1, 1])*U(130, 230)); to = T[k, :2] - tp
    if not inb(tp, 25): return no('laser')
    l['turret'] = [dict(p=rd(tp), kind='laser', aim=round(math.degrees(math.atan2(to[1], to[0])) + U(-15, 15), 1), reach=round(U(320, 480)), period=240, phase=round(U(0, 4), 2))]
    if not ok(l): return no('ok')
    return l, S, e
STG = [(st_gs, 14), (st_lv, 14), (st_sp, 14), (st_pm, 14)]
def gen(r, c=None, i=0):  # 단계마다 여러 번, 앞 단계로 되돌아감
    if c is None: c = st0(r, None)
    if i == len(STG): return c[0], c[1]
    f, n = STG[i]
    for _ in range(n):
        x = f(r, copy.deepcopy(c))
        if x:
            y = gen(r, x, i+1)
            if y: return y
def ok(l):
    P = [q['p'] for q in l['planets']] + [l['pulsar'][0]['p']]; t = l['turret'][0]['p']; c = l['cs']
    return all(inb(p, 45) for p in P) and inb(l['G'], 48) and inb(t, 22) and all(dist(P[i], P[j]) > (175 if i < 4 else 125) for i in range(5) for j in range(i)) and dist(P[GS], P[LV]) > 215 \
        and all(dist(l['G'], p) > 98 for p in P) and all(dist(t, p) > 95 for p in P + [l['ship']]) and 195 < c['x'] < 420 and abs(c['tilt']) < 20 and .33 <= l['fuel'] <= .9 and dist(P[GS], P[SP]) > 260 and 280 <= l['vmax'] <= 480 and l['ship'][0] > 70
def samples(l, S, n=12000, seed=7, step=10):
    r = np.random.default_rng(seed); Ls = np.arange(0, 240, step); m = n//len(Ls); t = tk(l)
    a = r.integers(max(0, S[1]-45), S[1]+45, m); nn = r.integers(3, t+1, m); g = r.integers(max(0, S[3]-60), S[3]+60, m); n2 = r.integers(3, min(t, 34)+1, m)
    return Ls, a, nn, g, n2
def run(l, X, maxf=MF):
    Ls, a, n, g, m = X; return F.run(full(l), np.repeat(Ls, len(a)), *[np.tile(x, len(Ls)) for x in (a, n, g, m)], maxf=maxf)
def res(l, X, key='res', maxf=MF): return run(l, X, maxf)[key].reshape(len(X[0]), -1)
def nofuel(l, X):  # 요정 급유만 끔
    o = F.M.SPRITE_FUEL; F.M.SPRITE_FUEL = 0.0
    try: return res(l, X)
    finally: F.M.SPRITE_FUEL = o
def single(l, X):
    a1 = np.repeat(np.arange(0, 210, 7), 12); n1 = np.tile(np.linspace(3, tk(l)+8, 12).astype(int), 30); z = np.zeros_like(a1); return res(l, (X[0], a1, n1, z, z)) == 1
def idle(l, step=1): return int((F.run(full(l), np.arange(0, 240, step), 0, 0, 0, 0, maxf=MF)['res'] == 1).sum())
def off(l, k, i=0, it='ability_off'):
    l = copy.deepcopy(l); (l['cs'] if k == 'cs' else l[k][i])['item'] = it; return l
VAR = [('gs', 'planets', GS), ('lava', 'planets', LV), ('sp', 'planets', SP), ('M', 'planets', PM), ('pul', 'pulsar', 0), ('las', 'turret', 0), ('com', 'cs', 0)]
def variants(l): return {n: off(l, k, i, 'gravity_off' if n == 'M' else 'ability_off') for n, k, i in VAR}
ITEMS = ('ability_off', 'gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert')
def idle_items(l, step=2):  # 아이템 하나 + 밀기 없음 = WIN이면 안 됨
    o = {}
    for k, i, n in [('planets', j, n) for j, n in enumerate(('gs', 'lava', 'sp', 'M'))] + [('pulsar', 0, 'pul')]:
        for it in ITEMS:
            if it == 'ability_off' and n == 'M': continue
            c = idle(off(l, k, i, it), step)
            if c: o[n + ':' + it] = c
    for k, n in (('turret', 'las'), ('cs', 'com')):
        c = idle(off(l, k), step)
        if c: o[n] = c
    return o
BD = np.arange(-9, 10); CC = np.random.default_rng(3).integers(-8, 9, (50, 5)); CC[0] = 0
def bands(l, S, maxf=MF, got=False):  # robust 비슷: 해법 둘레 ±9f, 뒤 조작은 ±8 안에서 다시 맞춤
    k, i, c = [x.ravel() for x in np.meshgrid(range(5), range(19), range(50), indexing='ij')]; n = len(k)
    P = np.tile(np.array(S), (n, 1)) + CC[c]*(np.arange(5)[None] > k[:, None]); P[np.arange(n), k] += BD[i]; P[:, 1:] = np.maximum(P[:, 1:], 0); P[:, 0] %= 240
    q = F.run(full(l), *P.T, maxf=maxf); w = (q['res'] == 1) & (q['got'] if got else True); Hh = np.zeros((5, 19), bool); np.logical_or.at(Hh, (k, i), w); out = []
    for h in Hh:
        if not h[9]: out.append(0); continue
        a = b = 9
        while a > 0 and h[a-1]: a -= 1
        while b < 18 and h[b+1]: b += 1
        out.append(b-a+1)
    return out
clip = lambda x: max(0., min(1., x))
def score(l, S, cur=0., n=9600):
    X = samples(l, S, n); w = res(l, X) == 1; m = int(w.sum())
    if m < 12: return dict(s=m*1e-6, n=m)
    A = w.any(1); Lw = float(A.mean()); dens = float(w.sum()/A.sum()/w.shape[1]); s1 = single(l, X).any(1); one = float((s1 & A).sum()/A.sum()); nf = float(((nofuel(l, X) == 1) & w).sum()/m); idl = idle(l, 2)
    o = dict(n=m, Lw=round(Lw, 3), dens=round(dens, 3), one=round(one, 2), nf=round(nf, 2), idle=idl)
    s = min(1., dens/.05)*clip(Lw/.2)*max(.05, 1-4*max(0, Lw-.36))*(1-.7*one)*(1-.7*nf)*(1 if idl == 0 else .3); o['s'] = s
    if s < cur: return dict(o, s=0)
    i, j = np.where(w); V = np.stack([X[0][i], X[1][j], X[2][j], X[3][j], X[4][j]], 1); sc = np.array([(np.abs(V - v) <= (20, 9, 6, 9, 6)).all(1).sum() for v in V[:400]])
    B = [(min(b), sum(b), b, V[q].tolist()) for q in np.argsort(-sc)[:5] for b in [bands(l, V[q].tolist())]]; b = max(B); o['band'] = b[2]; o['sol'] = b[3]; s *= clip((b[0]-1)/8)*.9 + .1; o['s'] = s
    if s*1.2 < cur: return dict(o, s=0)
    ch = {}
    for nm, l2 in variants(l).items():
        w2 = res(l2, X) == 1; lost = float((w & ~w2).sum()/m); new = float((w2 & ~w).sum()/m); L2 = float(w2.any(1).mean()); ch[nm] = (round(lost, 2), round(new, 2), round(L2, 2))
        if nm in ('gs', 'lava'): f = .15+.85*clip((lost+new)/.4)
        elif nm in ('las', 'com'): f = .5+.5*clip((L2/Lw-1)/.35)
        else: f = .4+.6*clip((lost+.4*new)/.3)
        s *= f*(1.2 if nm == 'gs' else 1)
        if s*1.2 < cur: return dict(o, s=0)
    o['ch'] = ch; ii = idle_items(l, 6); o['ii'] = ii; s *= .8**len(ii); o['s'] = s; return o
def mut(l, S, r, sc):
    l = copy.deepcopy(l); S = list(S); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 16))
        if k < 6: q = l['planets'][[0, 1, 2, 3, 0, 1][k]]; q['p'] = rd(np.array(q['p']) + N(0, 9*sc, 2))
        elif k == 6: q = l['pulsar'][0]; q['p'] = rd(np.array(q['p']) + N(0, 10*sc, 2)); q['phase'] = round((q['phase'] + N(0, .15*sc)) % 1, 2)
        elif k in (7, 8): q = l['planets'][[GS, SP][k-7]]; q['fan'] = round((q['fan'] + N(0, 9*sc)) % 360, 1)
        elif k == 9: l['G'] = rd(np.array(l['G']) + N(0, 14*sc, 2))
        elif k == 10: l['vmax'] = float(round(l['vmax'] + N(0, 12*sc)))
        elif k == 11: l['v0'] = rd(np.array(l['v0']) + N(0, 5*sc, 2))
        elif k == 12: l['fuel'] = round(float(l['fuel'] + N(0, .04*sc)), 2)
        elif k == 13: q = l['cs']; q['x'] = round(q['x'] + N(0, 14*sc), 1); q['ph'] = round((q['ph'] + N(0, .5*sc)) % 4, 2)
        elif k == 14: q = l['turret'][0]; q['p'] = rd(np.array(q['p']) + N(0, 14*sc, 2)); q['aim'] = round(q['aim'] + N(0, 5*sc), 1); q['phase'] = round((q['phase'] + N(0, .5*sc)) % 4, 2)
        else: q = l['planets'][int(r.integers(0, 3))]; q['cls'] = int(r.integers(1, 3)) if q.get('strong') and q['ab'] == 'sprite' else int(r.integers(0, 2))
    return l, S
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); ng = nok = 0; K = int(os.environ.get('TOP', 6))
    if len(sys.argv) > 3: pool = [(score(l, S), l, S) for o, l, S in json.load(open(sys.argv[3]))[:K]]
    else:
        C = []
        while time.time() - t0 < secs*.55:
            ng += 1; x = gen(r)
            if x and ok(x[0]): nok += 1; C.append((score(*x),) + x)
        C.sort(key=lambda o: -o[0]['s']); pool = C[:K]; print('gen', ng, 'ok', nok, FAIL, 'nonzero', sum(o[0]['s'] > 1e-3 for o in C))
    print([round(o[0]['s'], 4) for o in pool], round(time.time()-t0), flush=True); it = 0
    while pool and time.time() - t0 < secs:
        i = int(r.integers(len(pool))); o, l, S = pool[i]; l2, S2 = mut(l, S, r, r.choice([.3, 1, 2]))
        if not ok(l2): continue
        o2 = score(l2, S2, o['s']); it += 1
        if o2['s'] > o['s']: pool[i] = (o2, l2, o2.get('sol', S2))
    pool.sort(key=lambda o: -o[0]['s']); json.dump(pool, open(f't147f_g_{seed}.json', 'w')); print('it', it)
    for o in pool[:6]: print(json.dumps(o[0]))
