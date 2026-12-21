# T147d 본 맵 2 생성기(강화 TGF 관여 우선): 반사판에 튕긴 뒤 "강화 영역 안에서 민" 길만 닿는 자리를 Goal로 고른다. 본 맵 1은 t147d_g(gen1·hole).
# python t147d_g2.py <seed> <secs> → _t147d_c2.txt에 덧붙임
import os; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
import sys, json, time, math, numpy as np, t147d_fast as fast, t147d_g as g
g.res = fast.res; U = g.U; PER = 240; BODY = {0: 40, 1: 50, 2: 62}; ST = {}
def fail(k): ST[k] = ST.get(k, 0) + 1
def traj(l, A, N, Ls, maxf=640):
    o = fast.run(l, A, N, Ls, maxf, trace=True); X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    e = np.where(o['res'] != 0, o['fr'], X.shape[0]); m = np.arange(X.shape[0])[:, None] >= e[None] - 1; X = np.where(m, np.nan, X); Y = np.where(m, np.nan, Y)
    return X, Y, np.tile(A, len(Ls)), np.tile(N, len(Ls))
def last(m): return np.where(m.any(0), m.shape[0] - 1 - np.argmax(m[::-1], 0), -1)
def first(m): return np.where(m.any(0), np.argmax(m, 0), 99999)
def pickv(r, X, Y, t0, lo, hi, cond):   # 레인마다 t0 뒤 lo..hi 프레임의 점 하나
    T = X.shape[0]; ids = np.where(t0 >= 0)[0]
    for q in r.permutation(ids)[:60]:
        t = int(t0[q] + r.integers(lo, hi))
        if t + 1 >= T or not np.isfinite(X[t+1, q]) or not cond(X[t, q], Y[t, q]): continue
        return float(X[t, q]), float(Y[t, q]), math.atan2(Y[t+1, q]-Y[t, q], X[t+1, q]-X[t, q])
    return None
Aw = np.array([0, 40, 90, 150, 220, 300]); A_, N_ = g.mk(Aw, np.array([0, 16, 32, 48])); LS = np.arange(0, 240, 20)
A2, N2 = g.mk(np.arange(0, 391, 15), np.arange(0, 49, 6)); L2 = np.arange(0, 240, 10)
A0 = np.array([0, 0]); N0 = np.array([0, 0])
def dist(X, Y, p): return np.hypot(X - p[0], Y - p[1])
def gen2(r, c):
    c = dict(c); X, Y, _, _ = traj(g.lay(c, 0), A0, N0, L2); b = c['bl']['p']
    p = pickv(r, X, Y, last(dist(X, Y, b) < 150), 5, 90, lambda x, y: g.inmap(x, y, 90) and g.clear((x, y), c, 130) and math.dist((x, y), c['oh']) > 70)
    if not p: return fail('norf')
    c['rf'] = dict(p=p[:2], ang=p[2] + float(r.choice([-1, 1]))*math.radians(U(r, 25, 85)), len=U(r, 110, 155))
    X, Y, _, _ = traj(g.lay(c, 2), A0, N0, L2)
    p = pickv(r, X, Y, last(dist(X, Y, c['rf']['p']) < 60), 25, 90, lambda x, y: g.inmap(x, y, 90) and math.dist((x, y), c['rf']['p']) > 130)
    if not p: return fail('notg')
    k = int(r.integers(0, 3)); q = g.side(p[0], p[1], p[2] + float(r.choice([-1, 1]))*math.pi/2, BODY[k] + U(r, 30, 85))
    if not g.inmap(*q, 70) or not g.clear(q, c, 130) or math.dist(q, c['oh']) < 190: return fail('tgpos')
    c['tg'] = dict(p=q, cls=k, ph=0.0); return c
def goals(r, c):
    X, Y, A, N = traj(g.lay(c, 2, tg='ability_off'), A2, N2, L2[::2])   # 섬광 무관하게 보려고 무효 배치 + 위상은 뒤에서
    tb = last(dist(X, Y, c['rf']['p']) < c['rf']['len']/2 + 14); d = dist(X, Y, c['tg']['p']); R = BODY[c['tg']['cls']] + 135
    tt = np.arange(X.shape[0])[:, None]; ins = (d < R) & (tt > tb[None]) & (tb >= 0)[None]; ti = first(ins); to = last(ins)
    late = (tb >= 0) & (ti < 9999) & (A >= ti - 4) & (A < to - 10) & (N >= 6)
    if late.sum() < 12: fail('late'); return []
    near = (tt > to[None]) & (tt < to[None] + 110) & (to >= 0)[None]; H = {}
    def cells(m):
        t, q = np.nonzero(m & np.isfinite(X)); key = np.unique(np.stack([np.floor(X[t, q]/40), np.floor(Y[t, q]/40), q], 1).astype(int), axis=0); return key
    KL = cells(near & late[None]); KO = cells(np.isfinite(X) & ~late[None])
    from collections import Counter
    cl = Counter(map(tuple, KL[:, :2])); co = Counter(map(tuple, KO[:, :2])); S = sorted(((n - 0.25*co.get(k, 0), k) for k, n in cl.items() if n >= 8), reverse=True); out = []
    for s, k in S[:14]:
        G = (k[0]*40 + 20.0, k[1]*40 + 20.0)
        if s > 3 and g.inmap(*G, 60) and g.clear(G, c, 115) and math.dist(G, c['oh']) > 110: out.append(G)
    if not out: fail('goal')
    return out[:3]
def win(l): return fast.res(l, A2, N2, 10, 650) == 1
def pulsar(r, c):
    for _ in range(12):
        a = U(r, 0, 2*math.pi); q = g.side(c['G'][0], c['G'][1], a, U(r, 110, 190))
        if g.inmap(*q, 60) and g.clear(q, c, 130) and math.dist(q, c['oh']) > 190: return dict(c, pu=dict(p=q, on=1.0, off=1.0, ph=U(r, 0, 1)))
    return None
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); k1 = k2 = 0; f = open('_t147d_c2.txt', 'a')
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
                V = win(g.lay(c3, 2, tg='ability_off')); w0 = V.any(1).mean()
                if V.sum() < 10 or V[:, N2 == 0].any(): fail('v'); continue
                if win(g.lay(c3, 2, refl=False)).sum() > 0.03*V.sum(): fail('nr'); continue
                for ph in np.arange(0, 4, 0.5):
                    c4 = dict(c3, tg=dict(c3['tg'], ph=float(ph))); W = win(g.lay(c4, 2)); Vp = win(g.lay(c4, 2, tg='ability_off')); w = W.any(1).mean()
                    new = int((Vp & ~W).sum())
                    if W.sum() >= 8 and new >= 0.15*W.sum() and 0.12 <= w <= 0.45:
                        d = dict(w=round(float(w), 3), wo=round(float(Vp.any(1).mean()), 3), cells=int(W.sum()), new=new, h=h[2:]); print(json.dumps(d), flush=True); f.write(json.dumps(dict(d=d, c=c4)) + '\n'); f.flush()
    print('k1', k1, 'k2', k2, ST, g.STAT)
