# T152b robust.py 흉내: 이긴 입력마다 밀기 1 길이 띠(adapt = 밀기 2 시작을 ±8 안에서 다시 맞춤)를 재고 넓은 해법을 고름.
# python t152c_rb.py base|star [star x y] — 출력: (N0 adapt 띠, 고정 띠들, 해법, 연료 씀)
import sys, json, numpy as np, t152c_g as g
o, l, S = json.load(open('t152c_c.json'))[0]; md = sys.argv[1]

if md == 'star': l = dict(l, star=(float(sys.argv[2]), float(sys.argv[3])))
if md == 'spots': V = np.zeros((0, 5), int)
r = np.random.default_rng(11); T = int(round(l['fuel']*60)); I = lambda a, b: r.integers(a, b, 6000); X = [np.arange(0, g.PER, 4), I(0, 180), I(3, T + 1), I(0, 340), I(3, 3*T + 1)]
if md != 'spots': q = g.res(l, X, 'got' if md == 'star' else 'res'); w = (g.res(l, X) == 1) & (q.astype(bool) if md == 'star' else True); V = g.wins(X, w)
u = g.go(l, V.T)['used'] if len(V) else np.zeros(0); V = V[u <= (1.01 if md == 'star' else .9)]; V = V[np.random.default_rng(2).permutation(len(V))[:900]]; print('cands', len(V))
D = np.arange(-8, 9); E = np.arange(-8, 9); dd, ee = [x.ravel() for x in np.meshgrid(D, E, indexing='ij')]
def n0band(V):
    P = np.repeat(V, len(dd), 0); k = np.tile(np.arange(len(dd)), len(V)); P[:, 2] += dd[k]; P[:, 3] += -dd[k] + ee[k]; bad = (P[:, 2] < 1) | (P[:, 3] < 0); P = np.maximum(P, 0)
    qq = g.go(l, P.T); ok_ = (qq['res'] == 1) & (qq['got'] if md == 'star' else True) & ~bad; ok_ = ok_.reshape(len(V), len(D), len(E)).any(2); out = []
    for h in ok_:
        a = b = 8
        while h[8] and a > 0 and h[a-1]: a -= 1
        while h[8] and b < 16 and h[b+1]: b += 1
        out.append(int(b - a + 1) if h[8] else 0)
    return np.array(out)
if md == 'spots':  # 별 자리 후보마다: 별 해법 중 (N0 adapt 띠, 고정 L·a1·g 띠) 가장 좋은 것
    import math, time; t0 = time.time(); r = np.random.default_rng(11); T = int(round(l['fuel']*60)); I = lambda a, b: r.integers(a, b, 6000); X = [np.arange(0, g.PER, 4), I(0, 180), I(3, T + 1), I(0, 340), I(3, 3*T + 1)]
    V = g.wins(X, g.res(l, X) == 1); V = V[np.random.default_rng(1).permutation(len(V))[:3000]]; q = g.go(l, V.T, trace=True); x = np.array([t[0] for t in q['tr']]); y = np.array([t[1] for t in q['tr']]); fr = np.arange(len(x))[:, None]; x[fr >= q['fr'][None]] = np.nan
    SOL = json.loads(sys.argv[2]); _, Tb = g.xy(l, SOL); ob = [p['p'] for p in l['planets']] + [l['G'], l['refl'][0]['p'], l['geo'][0]['p']] + [t['p'] for t in l['turret']]; C = []
    for px in np.arange(300, 1500, 15.):
        for py in np.arange(50, 700, 15.):
            if min(math.dist((px, py), p) for p in ob) < 72 or np.hypot(Tb[:, 0]-px, Tb[:, 1]-py).min() < 40: continue
            hit = np.nanmin(np.hypot(x - px, y - py), 0) < g.F.M.STAR_R; s = float(hit.mean())
            if .15 <= s <= .35: C.append((px, py, s, hit))
    print('spots', len(C)); out = []
    for i in np.random.default_rng(0).permutation(len(C)):
        if time.time() - t0 > float(sys.argv[3]): break
        px, py, s, hit = C[i]; l = dict(l, star=(px, py)); md = 'star'; W = V[hit][:90]; nb = n0band(W) if len(W) else np.zeros(0, int)
        best = max([(min(int(nb[j]), b[3], b[4], 9)*3 + min(b[0], b[1], 9), int(nb[j]), b, W[j].tolist()) for j in np.argsort(-nb)[:10] for b in [g.bands(l, W[j].tolist(), got=True)]], default=None)
        if best: out.append((best[0], (px, py), round(s, 2)) + best[1:])
    out.sort(key=lambda x: -x[0]); [print(z) for z in out[:6]]; sys.exit()
nb = np.concatenate([n0band(c) for c in np.array_split(V, 9)]); idx = np.argsort(-nb)[:40]; print('N0 adapt hist', np.bincount(nb)[:18].tolist())
R = sorted([(int(nb[i]), min(b[0], b[1], b[3]), b, V[i].tolist()) for i in idx for b in [g.bands(l, V[i].tolist(), got=(md == 'star'))]], key=lambda x: (-min(x[0], 12) - min(x[1], 12), -sum(x[2])))
for x in R[:8]: print(x, round(float(g.go(l, [[y] for y in x[3]])['used'][0]), 2))
