# T142h Stage 118 본 맵 2 생성기(sim37): 본 맵 1(t142h_c1.json, 주황 블랙홀 없음) 위에 오렌지 바람 띠(답 ◆) → 반복 FRB → 가속 반사판 → Goal.
# python t142h_g2.py <seed> <secs> → 후보 json 줄
import sys, json, time, math, numpy as np, sim37, t142h_g1 as g1
W_, H_ = 1600, 756; PER = 360; FUEL = 0.8
def U(r, a, b): return float(r.uniform(a, b))
def lay2(c, wind=True, frb=True, refl=True, frb_off=False, boost_off=False, G=None, extra_p=(), extra=None, fuel=FUEL):
    l = g1.lay1(c, oh=False, fuel=fuel)
    P = list(extra_p)
    if frb and c.get('frb'):
        P.append(dict(p=tuple(c['frb']), cls=c['frbc'], ab='frb', strong=True, phase=c['frbph'], item='ability_off' if frb_off else None))
    l['planets'] = P
    if wind and c.get('wb'): l['wind'] = [dict(p=tuple(c['wb']), size=tuple(c['wbs']), ang=c['wba'])]
    if refl and c.get('rf'): l['refl'] = [dict(p=tuple(c['rf']), ang=c['rfa'], len=c['rfl'], boost=True, item='ability_off' if boost_off else None)]
    G = G or c.get('G')
    if G is not None: l['G'] = tuple(G)
    if extra: l.update(extra)
    return l
AS = np.arange(0, 91, 6); NS = np.arange(0, 49, 4); AA, NN = [x.ravel() for x in np.meshgrid(AS, NS, indexing='ij')]
def grid(l, code=1, step=8, maxf=1200):
    Ls = np.arange(0, PER, step); R = np.zeros((len(Ls), len(AA)), np.int8)
    for i, L in enumerate(Ls): R[i] = sim37.run(l, L+AA, L+AA+NN, L=int(L), maxf=int(L)+maxf)['res']
    return R == code
def cloud(l, Ls=range(0, PER, 24), sub=3, maxf=900):
    out = []   # (L, lane, X, Y, e)
    for L in Ls:
        o = sim37.run(l, L+AA[::sub], L+AA[::sub]+NN[::sub], L=L, maxf=L+maxf, trace=True)
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
        for q in range(X.shape[1]):
            e = int(o['fr'][q]) - L if o['res'][q] else X.shape[0]
            out.append((X[:e, q], Y[:e, q]))
    return out
def pick(r, tracks, after, cond, tmin=10):
    P = []
    for X, Y in tracks:
        t0 = after(X, Y)
        if t0 is None: continue
        for t in range(t0 + tmin, len(X) - 2, 8):
            if cond(X[t], Y[t]): P.append((X[t], Y[t], X[t+1]-X[t], Y[t+1]-Y[t]))
    return P[int(r.integers(len(P)))] if P else None
def inmap(x, y, m=90): return m < x < W_ - m and m < y < H_ - m
def gen(c0, r):
    c = dict(c0); hx, hy = c['hu']; RR = g1.HR*2.2
    def after_ring(X, Y):
        d = np.hypot(X-hx, Y-hy); i = np.where(d < RR)[0]; return int(i[-1]) if len(i) else None
    tr = cloud(g1.lay1(c, oh=False, fuel=FUEL))
    p = pick(r, tr, after_ring, lambda x, y: inmap(x, y, 120) and math.hypot(x-hx, y-hy) > c['sR'] + 70, tmin=15)
    if p is None: return None
    x, y, vx, vy = p; va = math.degrees(math.atan2(vy, vx)); turn = float(r.choice([-1, 1]))*U(r, 60, 120)
    c['wb'] = (x, y); c['wbs'] = (U(r, 150, 210), U(r, 70, 95)); c['wba'] = va + turn
    tr = cloud(lay2(c, frb=False, refl=False))
    def after_wb(X, Y):
        d = np.hypot(X-x, Y-y); i = np.where(d < 60)[0]; return int(i[-1]) if len(i) else None
    p = pick(r, tr, after_wb, lambda a, b: inmap(a, b, 110) and math.hypot(a-x, b-y) > 220, tmin=20)
    if p is None: return None
    rx, ry, vx, vy = p; c['rf'] = (rx, ry); c['rfl'] = U(r, 90, 130); c['rfa'] = math.atan2(vy, vx) + math.pi/2 + U(r, -0.6, 0.6)
    # FRB: 바람 띠 뒤 길과 반사판 사이 옆 160~260px
    mx, my = (x + rx)/2, (y + ry)/2; ang = math.atan2(ry-y, rx-x) + float(r.choice([-1, 1]))*math.pi/2
    off = U(r, 160, 260); c['frb'] = (mx + math.cos(ang)*off, my + math.sin(ang)*off); c['frbc'] = int(r.choice([0, 1])); c['frbph'] = U(r, 0, 3)
    if not inmap(*c['frb'], 70): return None
    return c
def goal_pts(c):
    rx, ry = c['rf']; tr = cloud(lay2(c), Ls=range(0, PER, 12)); P = []
    for X, Y in tr:
        d = np.hypot(X-rx, Y-ry); i = np.where(d < c['rfl']/2 + 12)[0]
        if not len(i): continue
        for dt in (30, 55, 80):
            t = int(i[-1]) + dt
            if t < len(X) - 1 and inmap(X[t], Y[t], 70) and math.hypot(X[t]-rx, Y[t]-ry) > 130: P.append((float(X[t]), float(Y[t])))
    if not P: return P
    P = np.array(P); ok = np.ones(len(P), bool)   # 바람 띠 없는 길에서 150px 밖
    for X, Y in cloud(lay2(c, wind=False), Ls=range(0, PER, 12), sub=2):
        for t in range(0, len(X), 4): ok &= np.hypot(P[:, 0]-X[t], P[:, 1]-Y[t]) > 150
    return [tuple(p) for p in P[ok]]
def ev(c, G, step=8):
    W = grid(lay2(c, G=G), step=step); w = float(W.any(1).mean())
    return W, w
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); c0 = json.load(open('t142h_c1.json'))
    r = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        c = gen(c0, r)
        if c is None: continue
        k += 1; pts = goal_pts(c)
        if len(pts) < 10: continue
        P = np.array(pts); key = np.floor(P/40).astype(int); u, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
        for t in np.argsort(-cnt)[:5]:
            G = tuple(float(v) for v in P[inv.ravel() == t].mean(0))
            W, w = ev(c, G)
            if not W.any() or W[:, NN == 0].any() or not (0.12 <= w <= 0.40): continue
            if grid(lay2(c, G=G, wind=False)).any(): continue
            Wf = grid(lay2(c, G=G, frb_off=True)); Wb = grid(lay2(c, G=G, boost_off=True))
            rf_, rb_ = Wf.sum()/W.sum(), Wb.sum()/W.sum()
            if 0.75 < rf_ < 1.33: continue
            print(json.dumps(dict(c=dict(c, G=G), w=round(w, 3), cells=int(W.sum()), frb_off=round(float(rf_), 2), boost_off=round(float(rb_), 2),
                                  wf=round(float(Wf.any(1).mean()), 3))), flush=True)
    print('tried', k, file=sys.stderr)
