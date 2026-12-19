# T142h Stage 118 본 맵 1 생성기(sim37): 출발 → 행성 곁 공전 원본 플라즈마 폭풍(박자 360f) → 허리케인 바깥 고리가 꺾음 → 주황 블랙홀.
# python t142h_g1.py <seed> <secs> → 후보 json 줄
import sys, json, time, math, numpy as np, sim37
W_, H_ = 1600, 756; PER = 360; HR = 40.0
def U(r, a, b): return float(r.uniform(a, b))
def storms(c):  # 원본 폭풍 ns개가 허리케인 둘레를 같은 궤도로 공전(엔진 orbit_target = 허리케인, 중력 없음)
    return [dict(orbit=(c['hu'][0], c['hu'][1], c['sR'], c['sw'], c['sph'] + 2*math.pi*k/c['ns']), r=40.0) for k in range(c['ns'])]
def hurr(c, off=False):
    d = dict(p=tuple(c['hu']), r=HR, strong=True, spin=c['hs'])
    if off: d['item'] = 'ability_off'
    return d
def lay1(c, oh=True, st=True, hu_off=False, fuel=1.0, extra=()):
    P = list(extra)
    S = (storms(c) if st else []) + [hurr(c, hu_off)]
    l = dict(ship=tuple(c['S']), v0=tuple(c['v0']), wb=(0, 0, W_, H_), fuel=fuel, vmax=600.0, planets=P, moons=[], storm=S)
    if oh: l['tess'] = dict(hole=[tuple(c['oh'])], room=None, points=[])
    return l
AS = np.arange(0, 61, 4); NS = np.arange(0, 61, 4); AA, NN = [g.ravel() for g in np.meshgrid(AS, NS, indexing='ij')]
def window(l, step=4, maxf=900):
    Ls = np.arange(0, PER, step); R = np.zeros((len(Ls), len(AA)), np.int8); C = np.zeros((len(Ls), len(AA)), int)
    for i, L in enumerate(Ls):
        o = sim37.run(l, L+AA, L+AA+NN, L=int(L), maxf=int(L)+maxf); R[i] = o['res']; C[i] = o['core_f']
    return R, C
def ev(c, step=4, **kw):
    R, C = window(lay1(c, **kw), step); W = R == 17
    return dict(win=round(float(W.any(1).mean()), 3), idle=int(W[:, NN == 0].any(1).sum()), cells=int(W.sum()),
                cf=[int(C[W].min()), int(C[W].max())] if W.any() else None, nmin=int(NN[W.any(0)].min()) if W.any() else 99)
def gen(r):
    S = (U(r, 80, 130), U(r, 280, 480)); a = math.radians(U(r, -12, 12)); sp = U(r, 160, 220)
    v0 = (sp*math.cos(a), sp*math.sin(a))
    c = dict(S=S, v0=v0)
    hx = U(r, 380, 700); hy = S[1] + (hx - S[0])*v0[1]/v0[0] + float(r.choice([-1, 1]))*U(r, 55, 85)
    c['hu'] = (hx, hy); c['hs'] = int(r.choice([-1, 1]))
    c['sR'] = U(r, 140, 185); c['sw'] = float(r.choice([-1, 1]))*2*math.pi/6.0; c['sph'] = U(r, 0, 2*math.pi); c['ns'] = int(r.choice([3, 4]))
    if not (c['sR'] + 50 < hy < H_ - c['sR'] - 50): return None
    # 주황 블랙홀 자리: 고리로 꺾인 길 위 점 중 고리 없는 길·방치 길에서 먼 점(블랙홀 없이)
    def cloud(l, idle=False):
        P = []
        for L in range(0, PER, 30):
            A_, N_ = (AA[:1]*0, AA[:1]*0) if idle else (AA[::5], NN[::5])
            o = sim37.run(l, L+A_, L+A_+N_, L=L, maxf=L+600, trace=True)
            X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
            for q in range(X.shape[1]):
                e = int(o['fr'][q]) - L if o['res'][q] else X.shape[0]
                for t in range(0, e, 6): P.append((float(X[t, q]), float(Y[t, q]), t))
        return np.array(P).reshape(-1, 3)
    lw = lay1(c, oh=False); P1 = cloud(lw); P0 = cloud(lay1(c, oh=False, hu_off=True)); PI = cloud(lw, idle=True)
    far = np.ones(len(P1), bool)
    for Q, dmin in ((P0, 170), (PI, 130)):
        for i in range(0, len(Q), 7): far &= np.hypot(P1[:, 0]-Q[i, 0], P1[:, 1]-Q[i, 1]) > dmin
    far &= (P1[:, 0] > 120) & (P1[:, 0] < W_ - 120) & (P1[:, 1] > 90) & (P1[:, 1] < H_ - 90) & (np.hypot(P1[:, 0]-hx, P1[:, 1]-hy) > c['sR'] + 60)
    pts = [tuple(p[:2]) for p in P1[far]]
    if len(pts) < 4: return None
    c['oh'] = pts[int(r.integers(len(pts)))]
    return c
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        c = gen(r)
        if c is None: continue
        k += 1; e = ev(c, step=12)
        if e['idle'] or not (0.12 <= e['win'] <= 0.5): continue
        e = ev(c, step=4)
        if e['idle'] or not (0.15 <= e['win'] <= 0.40) or e['nmin'] > 32: continue
        es = ev(c, step=12, st=False); eh = ev(c, step=12, hu_off=True)   # 폭풍 없음 → 창 넓어야, 허리케인 무효 → 코어 줄어야
        if es['win'] < e['win'] + 0.25 or eh['cells']*3 > 0.4*e['cells']: continue
        print(json.dumps(dict(c=c, ev=e, nost=es, huoff=eh)), flush=True)
    print('tried', k, file=sys.stderr)
