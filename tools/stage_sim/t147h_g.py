# T147h Stage 128 퍼즐: 블루 제트 → 밀기 1 → 자기꼬리 가로지르기 → 급유 캡슐 → 밀기 2 → 청색 거성 곁 → 자기장 행성·행성 M → Goal.
# 해법 S = [L, a1, N1, g, N2]. Goal은 표본 궤적의 통과 지도로 "밀기 하나나 캡슐을 빼면 못 닿는" 칸을 고름.
# python t147h_g.py gen <seed> <secs> | opt <seed> <secs> in.json ... → t147h_p_<seed>.json
import sys, json, time, math, copy, os, numpy as np, t147h_fast as F
from numba import njit, prange
W, H = 1680, 756; MF = 860; FAIL = {}; BJ, MT, MG, PM = 0, 1, 2, 3; V_ = np.array; ZB = {0: 40, 1: 50, 2: 62}
CS = 20; NX, NY = W//CS, H//CS; CC = np.array([((i+.5)*CS, (j+.5)*CS) for i in range(NX) for j in range(NY)])
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=60): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1
def tk(l): return int(round(l['fuel']*60))
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def go(l, S, maxf=MF, **kw): return F.run(l, *S, maxf=maxf, **kw)
def xy(l, S, maxf=MF): q = go(l, S, maxf, trace=True); return q, np.array([(a[0][0], a[1][0], a[2][0], a[3][0]) for a in q['tr']])
def head(T, k): return math.degrees(math.atan2(T[k, 3], T[k, 2]))
def side(T, k, off): h = head(T, k); return T[k, :2] + off*u(h + 90), h
def alive(q): return q['res'][0] not in (2, 10)
def near(T, c): return int(np.argmin(np.hypot(*(T[:, :2] - c).T)))
def tailc(q):  # C13과 같은 원 근사
    R = ZB[q['cls']] + 90; Ls = R + 230; return [(V_(q['p']) + u(q['tail'])*Ls*t, R + (30 - R)*t) for t in np.linspace(0, 1, 11)]
def st0(r, c):
    U = r.uniform; l = dict(ship=rd((U(75, 120), U(130, 620))), v0=rd(U(140, 210)*u(U(-30, 30))), wb=(0, 0, W, H), fuel=round(U(.38, .85), 2), margin=160., vmax=float(round(U(320, 430))), planets=[], sun=[], turret=[]); t = tk(l)
    return l, [int(U(0, 300)), int(U(20, 110)), int(U(.55, .98)*t), 0, 0], 0
def st_bj(r, c):
    l, S, e = c; U = r.uniform; _, T = xy(l, S); k = int(np.argmin(abs(T[:, 0] - U(220, 380)))); d = head(T, k) + U(-75, 75); p = T[k, :2] - u(d)*U(62, 108)
    if not inb(p, 50) or dist(p, l['ship']) < 115: return no('bj')
    l['planets'].append(dict(p=rd(p), cls=int(r.integers(0, 2)), ab='blue', dir=round(d % 360, 1))); q, T = xy(l, S)
    return (l, S, k) if alive(q) and q['jet_f'][0] > 5 else no('bjx')
def st_mt(r, c):
    l, S, e = c; U = r.uniform; _, T = xy(l, S); ks = [k for k in range(e, len(T)-2) if 520 < T[k, 0] < 800 and inb(T[k], 70)]
    if not ks: return no('mt0')
    k = ks[r.integers(len(ks))]; cls = int(r.integers(0, 3)); R = ZB[cls] + 90; a = head(T, k) + r.choice([-1, 1])*U(50, 130); p = T[k, :2] - u(a)*U(R + 30, R + 215)
    if not inb(p, 60) or dist(p, l['planets'][0]['p']) < 200: return no('mt1')
    l['planets'].append(dict(p=rd(p), cls=cls, ab='mag', strong=True, spin=int(r.choice([-1, 1])), tail=round(a % 360, 1))); q, T = xy(l, S)
    if not alive(q) or not 14 < q['mag_f'][0] < 110: return no('mt2')
    return l, S, k
@njit(cache=True, parallel=True)
def _catch(tr, f0, f1, Ls, K, A):  # 급유선 후보 K(x, y, cos, sin, reach, 위상 f) → 후보마다 (캡슐 받은 비율, 받는 출발 비율)
    nk = len(K); nL = len(Ls); m = tr.shape[2]//nL; out = np.zeros((nk, 2))
    for q in prange(nk):
        x0, y0, c, s, rc, ph = K[q]; tot = 0; nl = 0
        for i in range(nL):
            hit = 0
            for j in range(m):
                e = i*m + j
                for f in range(f0[e], f1[e]):
                    a = (f + Ls[i] + ph) % 300 - 30
                    if a < 0: continue
                    d = 18 + 3.0*a
                    if d > rc: continue
                    if (tr[f, 0, e] - x0 - c*d)**2 + (tr[f, 1, e] - y0 - s*d)**2 < 576: hit += 1; break
            tot += hit; nl += hit > .02*m
        out[q, 0] = tot/(nL*m); out[q, 1] = nl/nL
    return out
def st_tk(r, c):  # 밀기 1 뒤 받는 비율이 가장 큰 급유선
    l, S, e = c; U = r.uniform; _, T = xy(l, S); X = samples(l, S, 1800, 5, 25); X = (X[0], X[1], X[2], X[3], X[4]*0); q = run(l, X, trace=True); tr = np.ascontiguousarray(np.stack([a[:2] for a in q['tr']])); f1 = np.where(q['res'] > 0, np.minimum(q['fr'], len(tr)), len(tr)).astype(np.int64)
    P = [q_['p'] for q_ in l['planets']]; ks = [k for k in range(max(e + 15, S[1] + S[2] + 5), min(len(T)-2, e + 170)) if inb(T[k], 60) and dist(T[k], P[MT]) > 120]; K = []
    if not ks: return no('tk0')
    for _ in range(500):
        k = ks[r.integers(len(ks))]; a = head(T, k) + r.choice([0, 180]) + U(-60, 60); D = U(40, 330); p = T[k, :2] - u(a)*D; reach = round(min(750, D + U(30, 260)))
        if inb(p, 30) and inb(p + u(a)*reach, 20) and min(dist(p, z) for z in P) > 100: K.append((*rd(p), round(a % 360, 1), reach, round(float((30 + (D - 18)/3 - S[0] - k) % 300)/60, 2), k))
    if len(K) < 20: return no('tk1')
    M = np.array([(x, y, *u(a), rc, round(ph*60)) for x, y, a, rc, ph, k in K]); f0 = np.tile(X[1] + X[2], len(X[0])); o = _catch(tr, np.minimum(f0, f1).astype(np.int64), f1, X[0].astype(np.int64), M, 0); v = o[:, 0]*np.minimum(1, o[:, 1]/.3); i = int(np.argmax(v))
    if v[i] < .1: return no('tk2')
    x, y, a, rc, ph, k = K[i]; l['turret'] = [dict(p=(x, y), kind='tanker', aim=a, reach=rc, period=300, phase=ph)]
    q, T = xy(l, S)
    if q['cap_n'][0] < 1: return no('tk3')
    S[3] = max(0, k + int(U(-5, 45)) - S[1] - S[2]); S[4] = int(U(.2, .6)*tk(l)); return l, S, k
def st_gi(r, c):
    l, S, e = c; U = r.uniform; _, T = xy(l, S); ks = [k for k in range(e, min(len(T)-2, e + 170)) if inb(T[k], 60)]
    if not ks: return no('gi0')
    k = ks[r.integers(len(ks))]; p, h = side(T, k, r.choice([-1, 1])*U(200, 340))
    if not (120 < p[0] < W-120 and 60 < p[1] < H-60) or min(dist(p, q['p']) for q in l['planets']) < 330 or dist(p, l['turret'][0]['p']) < 235 or dist(p, l['ship']) < 480: return no('gi1')
    l['sun'] = [dict(p=rd(p), strong=True, period=float(r.choice([2.5, 5.0])), on=round(U(.8, 1.5), 2), phase=round(U(0, 5), 2))]; q, T = xy(l, S)
    return (l, S, near(T, p)) if alive(q) and q['cap_n'][0] else no('gi2')
def st_pl(r, c, ab):
    l, S, e = c; U = r.uniform; _, T = xy(l, S); ks = [k for k in range(max(e - 30, 0), min(len(T)-2, e + 200)) if inb(T[k], 60)]
    if not ks: return no('pl0')
    k = ks[r.integers(len(ks))]; p, h = side(T, k, r.choice([-1, 1])*U(75, 170)); q = dict(p=rd(p), cls=int(r.integers(0, 2)) if ab else 1); q.update(dict(ab='mag', spin=int(r.choice([-1, 1]))) if ab else {}); l['planets'].append(q)
    if not ok(l): return no('pl1')
    q, T = xy(l, S); return (l, S, near(T, p)) if alive(q) and q['cap_n'][0] else no('pl2')
def st_mg(r, c): return st_pl(r, c, True)
def st_pm(r, c): return st_pl(r, c, False)
STG = [(st_bj, 8), (st_mt, 14), (st_tk, 12), (st_gi, 40), (st_mg, 12), (st_pm, 12)]
def gen(r, c=None, i=0):
    if c is None: c = st0(r, None)
    if i == len(STG): return c[0], c[1]
    f, n = STG[i]
    for _ in range(n):
        x = f(r, copy.deepcopy(c))
        if x:
            y = gen(r, x, i+1)
            if y: return y
def ok(l):
    P = l['planets']; p = [q['p'] for q in P]; g = l['sun'][0]['p']; t = l['turret'][0]; e = V_(t['p']) + u(t['aim'])*t['reach']; mt = P[MT]; tc = tailc(mt); tip = V_(mt['p']) + u(mt['tail'])*(ZB[mt['cls']] + 350)
    if not (all(inb(z, 48) for z in p) and 120 < g[0] < W-120 and 60 < g[1] < H-60 and inb(t['p'], 26) and inb(e, 5) and l['ship'][0] > 70 and inb(l['ship'], 60) and -20 < tip[1] < H+20 and .3 <= l['fuel'] <= .9 and 300 <= l['vmax'] <= 450): return False
    if min(dist(g, z) for z in p) < 235 or dist(g, t['p']) < 230 or dist(p[BJ], l['ship']) < 112 or min(dist(t['p'], z) for z in p) < 95: return False
    if any(dist(p[i], p[j]) < 150 for i in range(len(p)) for j in range(i)): return False
    if len(P) > MG and any(dist(c, p[MG]) < R + ZB[P[MG]['cls']] + 92 for c, R in tc): return False
    if any(dist(c, z) < 75 for c, _ in tc[4:] for z in p if z != mt['p']): return False
    G = l.get('G'); return not G or (inb(G, 48) and min(dist(G, z) for z in p) > 98 and dist(G, g) > 238 and dist(G, t['p']) > 65)
def samples(l, S, n=10800, seed=7, step=15):
    r = np.random.default_rng(seed); Ls = np.arange(0, 300, step); m = n//len(Ls); t = tk(l); I = lambda a, b: r.integers(max(0, int(a)), max(1, int(b)), m)
    return Ls, I(S[1]-60, S[1]+61), I(3, t + 1), I(S[3]-60, S[3]+75), I(3, t + 1)
def full(X): return [np.repeat(X[0], len(X[1]))] + [np.tile(x, len(X[0])) for x in X[1:]]
def run(l, X, maxf=MF, **kw): return go(l, full(X), maxf, **kw)
def res(l, X, key='res', maxf=MF): return run(l, X, maxf)[key].reshape(len(X[0]), -1)
def z1(X): return [X[0], X[1], X[2]*0, X[2] + X[3], X[4]]   # 밀기 1 빼기(밀기 2 때는 그대로)
def z2(X): return [*X[:4], X[4]*0]
def nocap(l): l = copy.deepcopy(l); l['turret'] = []; return l
def idle(l, step=1): return int((F.run(l, np.arange(0, 300, step), 0, 0, 0, 0, maxf=1500)['res'] == 1).sum())
def off(l, k, i=0, it='ability_off'): l = copy.deepcopy(l); l[k][i]['item'] = it; return l
VAR = [('mt', 'planets', MT, 'ability_off'), ('gi', 'sun', 0, 'ability_off'), ('jet', 'planets', BJ, 'ability_off'), ('mg', 'planets', MG, 'ability_off'), ('M', 'planets', PM, 'gravity_off')]
def variants(l): return {n: off(l, k, i, it) for n, k, i, it in VAR}
ITEMS = ('ability_off', 'gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert')
def idle_items(l, step=6):
    o = {}
    for k, i, n in [('planets', j, n) for j, n in enumerate(('jet', 'mt', 'mg', 'M'))] + [('sun', 0, 'gi')]:
        for it in ITEMS:
            if n == 'M' and it == 'ability_off': continue
            c = idle(off(l, k, i, it), step)
            if c: o[n + ':' + it] = c
    return o
@njit(cache=True)
def _mark(tr, f1, Li, nL, R, CS, NX, NY):
    n = tr.shape[2]; out = np.zeros((nL, NX*NY), np.int32); st = np.full(NX*NY, -1, np.int64); K = int(R/CS) + 1
    for e in range(n):
        for f in range(0, f1[e], 2):
            x = tr[f, 0, e]; y = tr[f, 1, e]; ci = int(x//CS); cj = int(y//CS)
            for i in range(max(0, ci-K), min(NX, ci+K+1)):
                for j in range(max(0, cj-K), min(NY, cj+K+1)):
                    c = i*NY + j
                    if st[c] != e and (x - (i+.5)*CS)**2 + (y - (j+.5)*CS)**2 < R*R: st[c] = e; out[Li[e], c] += 1
    return out
def tmap(l, X, R=43.):
    q = run(l, X, trace=True); tr = np.stack([a[:2] for a in q['tr']]) if isinstance(q['tr'], list) else q['tr'][:, :2]; f1 = np.where(q['res'] > 0, np.minimum(q['fr'], len(tr)), len(tr)); m = len(X[1])
    return _mark(np.ascontiguousarray(tr).astype(np.float64), f1.astype(np.int64), np.repeat(np.arange(len(X[0])), m), len(X[0]), float(R), CS, NX, NY)
def goal(l, S, n=1800, lo=.2):
    l = dict(l); l.pop('G', None); X = samples(l, S, n, 5, 25); m = len(X[1]); A0 = tmap(l, X); A = A0 > 0; den = np.maximum(A.sum(0), 1); Lw = A.mean(0); dens = A0.sum(0)/den/m
    dr = [((tmap(l2, Y) > 0) & A).sum(0)/den for l2, Y in ((l, z1(X)), (l, z2(X)), (nocap(l), X), (l, (X[0], np.arange(0, 330, 6), np.full(55, 75), np.zeros(55, int), np.zeros(55, int))))]; id_ = tmap(l, [X[0]] + [np.zeros(1, int)]*4).sum(0) > 0
    v = np.minimum(1, Lw/lo)*(1 - np.clip(Lw - .42, 0, 1))*np.minimum(1, (dens/.04)**.7)*np.where(id_, .1, 1)
    for d, w in zip(dr, (.9, .9, .6, .8)): v = v*(1 - w*d)
    for q in l['planets']: v[np.hypot(*(CC - q['p']).T) < 102] = 0
    v[(np.hypot(*(CC - l['sun'][0]['p']).T) < 240) | (CC[:, 0] < 1050) | (CC[:, 0] > W-60) | (CC[:, 1] < 60) | (CC[:, 1] > H-60) | (np.hypot(*(CC - l['turret'][0]['p']).T) < 75)] = 0
    c = int(np.argmax(v)); return float(v[c]), rd(CC[c]), (round(float(Lw[c]), 2), round(float(dens[c]), 3), [round(float(d[c]), 2) for d in dr])
BD = np.arange(-9, 10); KI = [x.ravel() for x in np.meshgrid(range(5), range(19), indexing='ij')]
def bands(l, S, maxf=MF, got=False, key='res'):  # 조작 하나만 ±9f(다른 조작의 절대 프레임은 그대로)
    k, i = KI; P = np.tile(V_(S, int), (len(k), 1)); d = BD[i]; P[np.arange(len(k)), k] += d; mv = (k == 1) | (k == 2); P[mv, 3] -= d[mv]
    bad = (P[:, 1:] < 0).any(1); P[:, 1:] = np.maximum(P[:, 1:], 0); q = F.run(l, *P.T, maxf=maxf); w = q['resc'] if key == 'resc' else q['res'] == 1; out = []
    for h in (w & (q['got'] if got else True) & ~bad).reshape(5, 19):
        a = b = 9
        while h[9] and a > 0 and h[a-1]: a -= 1
        while h[9] and b < 18 and h[b+1]: b += 1
        out.append(int(b-a+1) if h[9] else 0)
    return out
def clip(x): return max(0., min(1., x))
def wins(X, w): i, j = np.where(w); return np.stack([X[0][i]] + [x[j] for x in X[1:]], 1)
def pick(l, V, k=24, m=300, **kw):
    sc = V_([(np.abs(V - v) <= (30, 9, 6, 9, 6)).all(1).sum() for v in V[:m]]); B = [(sum(min(x, 10) for x in b) + 4*min(min(b), 9), b, V[q].tolist()) for q in np.argsort(-sc)[:k] for b in [bands(l, V[q].tolist(), **kw)]]; return sorted(B, reverse=True)
def score(l, S, cur=0., n=10800):
    X = samples(l, S, n); w = res(l, X) == 1; m = int(w.sum())
    if m < 12: return dict(s=m*1e-6, n=m)
    A = w.any(1); Lw = float(A.mean()); dens = float(m/A.sum()/w.shape[1]); idl = idle(l, 5); D = [(res(l2, Y) == 1) for l2, Y in ((l, z1(X)), (l, z2(X)), (nocap(l), X))]; dr = [float((d.any(1) & A).sum()/A.sum()) for d in D[:2]]; nc = float(D[2].sum()/m)
    o = dict(n=m, Lw=round(Lw, 3), dens=round(dens, 4), drop=[round(x, 2) for x in dr], nc=round(nc, 2), idle=idl); s = min(1., (dens/.03)**.7)*clip(Lw/.2)*max(.05, 1-4*max(0, Lw-.38))*(1 if idl == 0 else .3)*(1 - .85*min(1, nc))
    for x in dr: s *= 1-.88*x
    a_ = np.arange(0, 330, 4); hd = res(l, (X[0], a_, a_*0 + 75, a_*0, a_*0)) == 1; hs = float((np.minimum(1, hd.sum(1)/8)*A).sum()/A.sum()); o['hold'] = round(hs, 2); s *= 1 - .92*hs  # 한 번 꾹
    o['s'] = s
    if s < cur: return dict(o, s=0)
    V = wins(X, w); u_ = go(l, V.T); V = V[(u_['used'] < .95) & (u_['cap_n'] > 0)]
    if len(V) < 3: return dict(o, s=s*.02)
    b = pick(l, V, 30, 400)[0]; o['band'] = b[1]; o['sol'] = b[2]; T_ = xy(l, b[2])[1]; s *= 1. if T_[:, 1].min() > 24 and T_[:, 1].max() < H - 24 and T_[:, 0].max() < W - 24 else .08; s *= clip((min(b[1])-1)/9)*.75 + .25*clip(b[0]/86); o['s'] = s
    if s*1.2 < cur: return dict(o, s=0)
    ch = {}
    for nm, l2 in variants(l).items():
        w2 = res(l2, X) == 1; lost = float((w & ~w2).sum()/m); new = float((w2 & ~w).sum()/m); ch[nm] = (round(lost, 2), round(new, 2), round(float(w2.any(1).mean()), 2)); s *= (.1 if nm == 'mt' else .4) + (.9 if nm == 'mt' else .6)*clip((lost+.4*new)/.4)
        if s*1.2 < cur: return dict(o, s=0)
    o['ch'] = ch; ii = idle_items(l, 12); o['ii'] = ii; s *= .8**len(ii); o['s'] = s; return o
def mut(l, r, sc):
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 15))
        if k < 4: q = l['planets'][k]; q['p'] = rd(V_(q['p']) + N(0, 9*sc, 2))
        elif k == 4: q = l['planets'][MT]; q['tail'] = round((q['tail'] + N(0, 8*sc)) % 360, 1)
        elif k == 5: q = l['planets'][BJ]; q['dir'] = round((q['dir'] + N(0, 8*sc)) % 360, 1)
        elif k == 6: q = l['sun'][0]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2))
        elif k == 7: q = l['sun'][0]; q['phase'] = round((q['phase'] + N(0, .4*sc)) % 5, 2); q['on'] = round(float(np.clip(q['on'] + N(0, .15*sc), .6, 1.7)), 2)
        elif k == 8: l['G'] = rd(V_(l['G']) + N(0, 14*sc, 2))
        elif k == 9: l['vmax'] = float(round(l['vmax'] + N(0, 12*sc)))
        elif k == 10: l['v0'] = rd(V_(l['v0']) + N(0, 5*sc, 2))
        elif k == 11: l['fuel'] = round(float(l['fuel'] + N(0, .05*sc)), 2)
        elif k == 12: q = l['turret'][0]; q['p'] = rd(V_(q['p']) + N(0, 12*sc, 2)); q['aim'] = round((q['aim'] + N(0, 5*sc)) % 360, 1); q['reach'] = round(q['reach'] + N(0, 20*sc))
        elif k == 13: q = l['turret'][0]; q['phase'] = round((q['phase'] + N(0, .3*sc)) % 5, 2)
        else: q = l['planets'][int(r.integers(0, 3))]; q['cls'] = int(r.integers(0, 3))
    return l
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); K = int(os.environ.get('TOP', 6)); ng = it = 0
    if md == 're':  # 앞부분(블루·꼬리·급유선·거성)은 두고 뒤 천체·밀기 2·Goal만 다시
        B = [(l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))[:K]]; C = []
        while time.time() - t0 < secs:
            l, S = copy.deepcopy(B[r.integers(len(B))]); l.pop('G', None); l['planets'] = l['planets'][:2]; b0 = S[1] + S[2]
            l['turret'][0]['phase'] = round((l['turret'][0]['phase'] + r.normal(0, .3)) % 5, 2); l['vmax'] = float(round(l['vmax'] + r.normal(0, 15))); l['fuel'] = round(float(np.clip(l['fuel'] + r.normal(0, .06), .36, .85)), 2)
            if r.random() < .5: q = l['sun'][0]; q['p'] = rd(V_(q['p']) + r.normal(0, 35, 2))
            S[3] = 0; S[4] = 0; q, T = xy(l, S); ng += 1
            if not alive(q) or q['cap_n'][0] < 1: no('cap'); continue
            c = near(T, l['sun'][0]['p']); S[3] = max(0, int(r.uniform(c - 90, c + 30)) - b0); S[4] = int(r.uniform(.2, .6)*tk(l)); x = None
            for _ in range(10):
                x = st_mg(r, (copy.deepcopy(l), list(S), c - 20)); y = x
                for _ in range(8 if x else 0):
                    y = st_pm(r, copy.deepcopy(x))
                    if y: break
                else: y = None
                if y: break
            if not y: continue
            l, S = y[0], y[1]; it += 1; v, G, info = goal(l, S)
            if v < .12: no('goal'); continue
            l['G'] = G
            if not ok(l): continue
            o = score(l, S); C.append((dict(o, v=round(v, 2), info=info), l, o.get('sol', S)))
        C.sort(key=lambda o: -o[0]['s']); pool = C[:K]; print('re', ng, 'built', it, 'scored', len(C), FAIL, round(time.time()-t0))
    elif md == 'gen':
        C = []
        while time.time() - t0 < secs:
            ng += 1; x = gen(r)
            if not x: continue
            l, S = x; it += 1; v, G, info = goal(l, S)
            if v < .08: no('goal'); continue
            l['G'] = G
            if not ok(l): continue
            o = score(l, S); C.append((dict(o, v=round(v, 2), info=info), l, o.get('sol', S)))
        C.sort(key=lambda o: -o[0]['s']); pool = C[:K]; print('gen', ng, 'built', it, 'scored', len(C), FAIL, round(time.time()-t0))
    else:
        pool = sorted([(score(l, S), l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))[:K]], key=lambda o: -o[0]['s'])[:K]; print([round(o[0]['s'], 4) for o in pool], round(time.time()-t0), flush=True)
        while time.time() - t0 < secs:
            i = int(r.integers(len(pool))); o, l, S = pool[i]; l2 = mut(l, r, r.choice([.3, 1, 2])); it += 1
            if not ok(l2): continue
            if r.random() < .25: v, G, _ = goal(l2, S); l2['G'] = G if v > 0 else l2['G']
            if not ok(l2): continue
            o2 = score(l2, S, o['s'])
            if o2['s'] > o['s']: pool[i] = (o2, l2, o2.get('sol', S))
        pool.sort(key=lambda o: -o[0]['s']); print('it', it)
    json.dump(pool, open(f't147h_p_{seed}.json', 'w'))
    for o in pool[:int(os.environ.get('SHOW', 5))]: print({k: v for k, v in o[0].items() if k != 'idle' or v}, o[2], [q['cls'] for q in o[1]['planets']])
