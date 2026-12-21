# T147d 본 맵 2 생성기(밀기 둘: 밀기 1 = 기둥 뒤, 밀기 2 = 튕긴 뒤 강화 영역 안. 강화 TGF 관여 우선): 반사판에 튕긴 뒤 "강화 영역 안에서 민" 길만 닿는 자리를 Goal로 고른다. 본 맵 1은 t147d_g(gen1·hole).
# python t147d_g3.py <seed> <secs> → _t147d_c3.txt에 덧붙임
import os; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
import sys, json, time, math, numpy as np, t147d_fast as fast, t147d_g as g
g.res = fast.res; U = g.U; PER = 240; BODY = {0: 40, 1: 50, 2: 62}; ST = {}
def fail(k): ST[k] = ST.get(k, 0) + 1
def lanes(Ls, a, n, A, N):   # 밀기 1 [a, a+n), 밀기 2 = 출발 뒤 A부터 N → fast.run 인자
    k = len(Ls)*len(A); return dict(A2=np.tile(A, len(Ls)), B2=np.tile(A + N, len(Ls)))
def go(l, a, n, A, N, Ls, maxf=640, trace=False):
    A = np.asarray(A); N = np.asarray(N); a = np.broadcast_to(a, A.shape); n = np.broadcast_to(n, A.shape)
    return fast.run(l, a, n, Ls, maxf, trace=trace, **lanes(Ls, a, n, A, N))
def traj(l, a, n, A, N, Ls, maxf=560):
    o = go(l, a, n, A, N, Ls, maxf, True); X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    e = np.where(o['res'] != 0, o['fr'], X.shape[0]); m = np.arange(X.shape[0])[:, None] >= e[None] - 1
    return np.where(m, np.nan, X), np.where(m, np.nan, Y), np.tile(A, len(Ls)), np.tile(N, len(Ls))
def last(m): return np.where(m.any(0), m.shape[0] - 1 - np.argmax(m[::-1], 0), -1)
def first(m): return np.where(m.any(0), np.argmax(m, 0), 99999)
def pickv(r, X, Y, t0, lo, hi, cond):   # 레인마다 t0 뒤 lo..hi 프레임의 점 하나
    T = X.shape[0]; ids = np.where(t0 >= 0)[0]
    for q in r.permutation(ids)[:60]:
        t = int(t0[q] + r.integers(lo, hi))
        if t + 1 >= T or not np.isfinite(X[t+1, q]) or not cond(X[t, q], Y[t, q]): continue
        return float(X[t, q]), float(Y[t, q]), math.atan2(Y[t+1, q]-Y[t, q], X[t+1, q]-X[t, q])
    return None
A2, N2 = g.mk(np.arange(60, 421, 12), np.arange(0, 41, 5)); L2 = np.arange(0, 240, 10); B1 = [(a, n) for a in range(0, 81, 10) for n in (8, 14, 20)]
def dist(X, Y, p): return np.hypot(X - p[0], Y - p[1])
def gen2(r, c):
    c = dict(c); b = c['bl']['p']; T = np.array(B1); Z = np.zeros(len(T), int) + 600
    X, Y, _, _ = traj(g.lay(c, 0), T[:, 0], T[:, 1], Z, Z*0, L2); nb = last(dist(X, Y, b) < 150); ok = (nb >= 0).reshape(len(L2), len(T))
    j = np.flatnonzero(ok.sum(0) >= 3)
    if not len(j): return fail('no1')
    j = int(r.choice(j)); sel = np.arange(len(L2))*len(T) + j; a, n = B1[j]; c['t1'] = (a, n)
    p = pickv(r, X[:, sel], Y[:, sel], nb[sel], 5, 90, lambda x, y: g.inmap(x, y, 90) and g.clear((x, y), c, 130) and math.dist((x, y), c['oh']) > 70)
    if not p: return fail('norf')
    c['rf'] = dict(p=p[:2], ang=p[2] + float(r.choice([-1, 1]))*math.radians(U(r, 25, 85)), len=U(r, 110, 155))
    Q = (a, n, np.array([600]), np.array([0]), L2); X, Y, _, _ = traj(g.lay(c, 2), *Q); tb = last(dist(X, Y, c['rf']['p']) < c['rf']['len']/2 + 8)
    if (tb >= 0).sum() < 3: return fail('nobounce')
    for _ in range(10):   # TGF 중력이 튕기기 전 길을 흩지 않는 자리만
        p = pickv(r, X, Y, tb, 25, 110, lambda x, y: g.inmap(x, y, 80) and math.dist((x, y), c['rf']['p']) > 110)
        if not p: return fail('notg')
        k = int(r.choice([0, 0, 1, 2])); q = g.side(p[0], p[1], p[2] + float(r.choice([-1, 1]))*math.pi/2, BODY[k] + U(r, 30, 95))
        if not g.inmap(*q, 60) or not g.clear(q, c, 125) or math.dist(q, c['oh']) < 180: fail('tgpos'); continue
        c2 = dict(c, tg=dict(p=q, cls=k, ph=0.0)); x, y, _, _ = traj(g.lay(c2, 2, tg='ability_off'), *Q)
        t2 = last(dist(x, y, c['rf']['p']) < c['rf']['len']/2 + 8); ins = (dist(x, y, q) < BODY[k] + 135) & (np.arange(x.shape[0])[:, None] > t2[None]) & (t2 >= 0)[None]
        if (ins.sum(0) > 35).sum() >= 3: return c2
        fail('tglost')
    return None
def goals(r, c):
    X, Y, A, N = traj(g.lay(c, 2, tg='ability_off'), *c['t1'], A2, N2, L2)   # 섬광 무관하게 보려고 무효 배치 + 위상은 뒤에서
    tb = last(dist(X, Y, c['rf']['p']) < c['rf']['len']/2 + 14); d = dist(X, Y, c['tg']['p']); R = BODY[c['tg']['cls']] + 135
    tt = np.arange(X.shape[0])[:, None]; ins = (d < R) & (tt > tb[None]) & (tb >= 0)[None]; ti = first(ins); to = last(ins)
    late = (tb >= 0) & (ti < 9999) & (A >= ti - 4) & (A < to - 10) & (N >= 6)
    if late.sum() < 8: fail('late'); return []
    near = (tt > to[None]) & (tt < to[None] + 110) & (to >= 0)[None]; H = {}
    def cells(m):
        t, q = np.nonzero(m & np.isfinite(X)); key = np.unique(np.stack([np.floor(X[t, q]/40), np.floor(Y[t, q]/40), q], 1).astype(int), axis=0); return key
    KL = cells(near & late[None]); KO = cells(np.isfinite(X) & ~late[None])
    Z = N == 0; zx = X[::4][:, Z].ravel(); zy = Y[::4][:, Z].ravel(); f_ = np.isfinite(zx); zx = zx[f_]; zy = zy[f_]   # 밀기 2 없는 길
    from collections import Counter
    cl = Counter(map(tuple, KL[:, :2])); co = Counter(map(tuple, KO[:, :2])); S = sorted(((n - 0.25*co.get(k, 0), k) for k, n in cl.items() if n >= 5), reverse=True); out = []
    for s, k in S[:14]:
        G = (k[0]*40 + 20.0, k[1]*40 + 20.0)
        if s > 1 and not (np.hypot(zx - G[0], zy - G[1]) < 48).any() and g.inmap(*G, 60) and g.clear(G, c, 115) and math.dist(G, c['oh']) > 110: out.append(G)
    if not out: fail('goal')
    return out[:3]
def win(l, t1): return (go(l, *t1, A2, N2, L2)['res'] == 1).reshape(len(L2), len(A2))
def pulsar(r, c):
    for _ in range(12):
        a = U(r, 0, 2*math.pi); q = g.side(c['G'][0], c['G'][1], a, U(r, 110, 190))
        if g.inmap(*q, 60) and g.clear(q, c, 130) and math.dist(q, c['oh']) > 190: return dict(c, pu=dict(p=q, on=1.0, off=1.0, ph=U(r, 0, 1)))
    return None
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); k1 = k2 = 0; f = open('_t147d_c3.txt', 'a')
    while time.time() - t0 < secs:
        c = g.gen1(r)
        if c is None: continue
        h = g.hole(r, c)
        if not h: continue
        k1 += 1; c = h[1]; te = time.time()
        while time.time() - te < 12 and time.time() - t0 < secs:
            c2 = gen2(r, c)
            if c2 is None: continue
            k2 += 1
            for G in goals(r, c2):
                c3 = pulsar(r, dict(c2, G=G))
                if c3 is None: fail('pu'); continue
                V = win(g.lay(c3, 2, tg='ability_off'), c3['t1']); w0 = V.any(1).mean()
                if V[:, N2 == 0].any(): fail('vidle'); continue
                if V.sum() < 6: fail('vfew'); continue
                if win(g.lay(c3, 2, refl=False), c3['t1']).sum() > 0.03*V.sum(): fail('nr'); continue
                for ph in np.arange(0, 4, 0.5):
                    c4 = dict(c3, tg=dict(c3['tg'], ph=float(ph))); W = win(g.lay(c4, 2), c3['t1']); Vp = win(g.lay(c4, 2, tg='ability_off'), c3['t1']); w = W.any(1).mean()
                    new = int((Vp & ~W).sum())
                    if W.sum() >= 5 and new >= 0.12*W.sum() and 0.12 <= w <= 0.45:
                        d = dict(w=round(float(w), 3), wo=round(float(Vp.any(1).mean()), 3), cells=int(W.sum()), new=new, h=h[2:]); print(json.dumps(d), flush=True); f.write(json.dumps(dict(d=d, c=c4)) + '\n'); f.flush()
    print('k1', k1, 'k2', k2, ST, g.STAT)
