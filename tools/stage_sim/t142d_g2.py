# T142d Stage 114 본 맵 2 생성기(sim36): 본 맵 1 후보(t142d_g1) 위에 자기장(답) · 초대질량 · Goal 고르기 → 자이언트 제트는 다음 단계.
# python t142d_g2.py <g1 줄 번호> <seed> <secs>
import sys, json, time, math, numpy as np, sim36, t142d_g1 as g1
W_, H_ = 1440, 756
def U(r, a, b): return float(r.uniform(a, b))
def lay2(c, mag=True, smbh=True, G=None, extra_p=(), worm=None, wind=None, jets=True, fuel=None):
    l = g1.lay1(c, oh=False, fuel=fuel or c.get('fuel', 0.8))
    if mag and c.get('mag'): l['planets'] = l['planets'] + [dict(p=tuple(c['mag']), cls=c['magc'], ab='mag', spin=c['spin'])]
    if smbh and c.get('sm'): l['smbh'] = [dict(p=tuple(c['sm']), phase=c['smph'])]
    if jets: l['planets'] = l['planets'] + [dict(j) for j in c.get('jets', [])]
    l['planets'] = l['planets'] + list(extra_p)
    if G is not None: l['G'] = tuple(G)
    elif c.get('G'): l['G'] = tuple(c['G'])
    if worm: l['worm'] = worm
    if wind: l['wind'] = [wind]
    return l
def lay1(c, **kw):  # 본 맵 1(초대질량·제트 포함)
    l = g1.lay1(c, **kw)
    if c.get('sm'): l['smbh'] = [dict(p=tuple(c['sm']), phase=c['smph'])]
    l['planets'] = l['planets'] + [dict(j) for j in c.get('jets', [])]
    return l
AS = np.arange(0, 91, 6); NS = np.arange(0, 37, 3); AA, NN = [g.ravel() for g in np.meshgrid(AS, NS, indexing='ij')]
def grid(l, code, Ls, maxf=1100):
    R = np.zeros((len(Ls), len(AA)), np.int8)
    for i, L in enumerate(Ls):
        R[i] = sim36.run(l, L+AA, L+AA+NN, L=int(L), maxf=int(L)+maxf)['res']
    return R == code
def m1ok(c, step=8):
    W = grid(lay1(c), 17, np.arange(0, 240, step), maxf=900)
    return round(float(W.any(1).mean()), 3), int(W[:, NN == 0].any(1).sum())
def goal_pts(c, r, Ls=range(0, 720, 60)):
    l = lay2(c); sm = np.array(c['sm']); pts = []
    for L in Ls:
        o = sim36.run(l, L+AA, L+AA+NN, L=int(L), maxf=int(L)+1000, trace=True); tr = o['tr']
        X = np.array([t[0] for t in tr]); Y = np.array([t[1] for t in tr])   # (T, n)
        T = X.shape[0]; d = np.hypot(X - sm[0], Y - sm[1]); fr = o['fr'] - L
        for j in range(X.shape[1]):
            alive = min(int(fr[j]) if o['res'][j] else T, T)
            near = np.where(d[:alive, j] < 170)[0]
            if len(near) == 0: continue
            t1 = near[-1]
            for dt in (20, 40, 70, 100):
                t = t1 + dt
                if t < alive - 1 and 60 < X[t, j] < W_ - 60 and 60 < Y[t, j] < H_ - 60 and d[t, j] > 200: pts.append((float(X[t, j]), float(Y[t, j])))
    return pts
def flyby(c, G, W, Ls):
    l = lay2(c, G=G); sm = np.array(c['sm']); ok = 0; tot = 0
    for i in np.where(W.any(1))[0][::2]:
        L = int(Ls[i]); j = np.where(W[i])[0]
        o = sim36.run(l, L+AA[j], L+AA[j]+NN[j], L=L, maxf=L+1100, trace=True)
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); d = np.hypot(X - sm[0], Y - sm[1])
        for q in range(len(j)):
            e = int(o['fr'][q]) - L; tot += 1; ok += d[:max(e, 1), q].min() < 175
    return ok/max(tot, 1)
def gen(c0, r):
    c = dict(c0); S = c['S']
    c['mag'] = (U(r, 380, 640), S[1] + r.choice([-1, 1])*U(r, 70, 150)); c['magc'] = int(r.choice([0, 1])); c['spin'] = int(r.choice([-1, 1]))
    if not (50 < c['mag'][1] < H_ - 50): return None
    l = lay2(dict(c, sm=None)); pts = []
    for L in range(0, 240, 30):
        o = sim36.run(l, L+AA[::3], L+AA[::3]+NN[::3], L=L, maxf=L+500, trace=True)
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
        for q in range(X.shape[1]):
            e = int(o['fr'][q]) - L if o['res'][q] else X.shape[0]
            for t in range(60, min(e, 400) - 2, 20):
                if 520 < X[t, q] < 1250 and 60 < Y[t, q] < 420: pts.append((X[t, q], Y[t, q], X[t+1, q]-X[t, q], Y[t+1, q]-Y[t, q]))
    if len(pts) < 5: return None
    x, y, vx, vy = pts[int(r.integers(len(pts)))]; vl = math.hypot(vx, vy) + 1e-9; sg = r.choice([-1, 1]); off = U(r, 90, 190)
    c['sm'] = (x - vy/vl*off*sg, y + vx/vl*off*sg); c['smph'] = U(r, 0, 360); c['fuel'] = 0.8
    if not (100 < c['sm'][0] < W_ - 100 and 80 < c['sm'][1] < 420): return None
    return c
def gen_old(c0, r):
    c = dict(c0); S = c['S']
    c['mag'] = (U(r, 380, 640), S[1] + r.choice([-1, 1])*U(r, 70, 150)); c['magc'] = int(r.choice([0, 1])); c['spin'] = int(r.choice([-1, 1]))
    c['sm'] = (U(r, 600, 1050), U(r, 150, 330)); c['smph'] = U(r, 0, 360); c['fuel'] = 0.8
    if not (50 < c['mag'][1] < H_ - 50): return None
    return c
if __name__ == '__main__':
    idx, seed, secs = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
    C = [json.loads(x) for x in open('_t142d_g1.txt')]; C.sort(key=lambda d: -d['ev']['cells']); c0 = C[idx]['c']
    r = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        c = gen(c0, r)
        if c is None: continue
        k += 1
        w1, id1 = m1ok(c)
        if id1 or not (0.15 <= w1 <= 0.45): continue
        # 자기장 없으면 초대질량 근처에 못 가야(답이 판단을 만듦): 표본 비교는 나중에, 여기선 Goal 후보만
        pts = goal_pts(c, r, Ls=range(0, 720, 16))
        if len(pts) < 20: continue
        P = np.array(pts); key = np.floor(P/36).astype(int); u, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
        top = np.argsort(-cnt)[:6]
        for G in [tuple(P[inv.ravel() == t].mean(0)) for t in top]:
            Wm = grid(lay2(c, G=G), 1, np.arange(0, 720, 16))
            if not Wm.any(): continue
            Wn = grid(lay2(c, G=G, mag=False), 1, np.arange(0, 720, 16))
            wm = float(Wm.any(1).mean())
            if Wn.sum() == 0 and 0.05 <= wm <= 0.6:
                fb = flyby(c, G, Wm, np.arange(0, 720, 16))
                if fb < 0.6: continue
                print(json.dumps(dict(c=dict(c, G=G), w1=w1, wm=round(wm, 3), cells=int(Wm.sum()), idle=int(Wm[:, NN == 0].sum()), fb=round(fb, 3))), flush=True)
    print('tried', k, file=sys.stderr)
