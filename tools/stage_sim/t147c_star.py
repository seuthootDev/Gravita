# T147c 별 자리: 창 안 L들의 좋은 승리 궤적을 모아 후보 점마다 별/WIN(반경 34)을 잼, 기본 해법 길에서 DB 이상 떨어진 점만.
# python t147b_star.py <lay.json>  → 후보 출력.  python t147b_star.py <lay.json> x,y → 별 해법(띠 최솟값 최대)
import sys, os, json, numpy as np, sim40
os.environ["AMIN0"] = str(json.load(open(sys.argv[1]))['_c'][1] - 20); os.environ['AMAX'] = str(json.load(open(sys.argv[1]))['_c'][1] + 24); os.environ['GMAX'] = '160'
import t147c_g as S, t147c_opt as O
l = json.load(open(sys.argv[1])); c0 = l['_c']
if len(sys.argv) > 2: l['star'] = tuple(map(float, sys.argv[2].split(',')))
Ls = [L for L in range(0, 720, 2) if (L - c0[0]) % 720 <= 24 or (c0[0] - L) % 720 <= 24]
ax, o = S.lattice(l, (2, 4, 2, 4, 3), Ls=Ls); W = o['res'] == 1; g = S.goodmask(o, W) & ~W[:, :, :, :, :1] & ~W[:, :, :1]
idx = np.argwhere(g); print('good', len(idx), flush=True)
def cs(ii): return np.array([[int(ax[k][i[k]]) for k in range(5)] for i in ii])
if len(sys.argv) < 3:
    rng = np.random.default_rng(0); sel = idx[rng.choice(len(idx), min(1500, len(idx)), replace=False)]; C = cs(sel)
    L, A, N1, G, N2 = c0; base = sim40.run(l, [L + A], [L + A + N1], A2=[L + A + N1 + G], B2=[L + A + N1 + G + N2], L=L, maxf=L + S.MAXF, trace=True)['tr']
    base = np.array([[t[0][0], t[1][0]] for t in base])
    xs, ys = np.arange(40, 1580, 20), np.arange(40, 720, 20); hit = np.zeros((len(xs), len(ys)))
    for L in sorted(set(C[:, 0])):
        c = C[C[:, 0] == L]; A = L + c[:, 1]; B = A + c[:, 2]; A2 = B + c[:, 3]; B2 = A2 + c[:, 4]
        tr = sim40.run(l, A, B, A2=A2, B2=B2, L=int(L), maxf=int(L) + S.MAXF, trace=True)['tr']
        X = np.array([t[0] for t in tr]); Y = np.array([t[1] for t in tr])
        for j in range(X.shape[1]):
            d = np.hypot(xs[:, None, None] - X[None, None, ::2, j], ys[None, :, None] - Y[None, None, ::2, j]).min(-1); hit += d < 34
    ratio = hit/len(C); db = np.hypot(xs[:, None, None] - base[None, None, :, 0], ys[None, :, None] - base[None, None, :, 1]).min(-1)
    far = np.ones_like(ratio, bool)
    for p in l['planets']: far &= np.hypot(xs[:, None] - p['p'][0], ys[None, :] - p['p'][1]) > {0: 40, 1: 50, 2: 62}[p['cls']] + 40
    ok = (db > float(os.environ.get('DB', 60))) & (ratio >= 0.15) & (ratio <= 0.35) & far
    for k in np.argsort(-(ok*(1 - abs(ratio - 0.25))).ravel())[:int(os.environ.get('TOP', 12))]:
        i, j = np.unravel_index(k, ratio.shape)
        if ok[i, j]: print('star', xs[i], ys[j], 'ratio', round(ratio[i, j], 3), 'dbase', round(db[i, j]))
else:
    l['star'] = tuple(map(float, sys.argv[2].split(','))); gs = g & o['got']
    print('star/good', round(float(gs.sum()/g.sum()), 3), flush=True)
    sel = np.argwhere(gs); rng = np.random.default_rng(1); sel = sel[rng.choice(len(sel), min(int(os.environ.get('K', 120)), len(sel)), replace=False)]
    def sb(c):  # 별 띠: 별 먹는 좋은 승리
        P = []
        for k in range(5):
            for d in O.D: v = list(c); v[k] += d; P.append(v)
        q = O.run1(l, P); w0 = (q['res'] == 1) & (q['wind_f'] > 0) & (q['got'] > 0); w = []
        for k in range(5):
            wk = w0[k*17:(k+1)*17]
            if not wk[8]: w.append(0); continue
            a = b = 8
            while a > 0 and wk[a - 1]: a -= 1
            while b < 16 and wk[b + 1]: b += 1
            w.append(b - a + 1)
        return w
    best = None
    for c in cs(sel):
        if c[1] < 4: continue
        w = sb(list(c))
        if best is None or (min(w), sum(w)) > (min(best[1]), sum(best[1])): best = (list(map(int, c)), w); print(best, flush=True)
