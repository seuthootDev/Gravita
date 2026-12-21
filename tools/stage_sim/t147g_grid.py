# T147g: 출발 L 하나에서 (a1, N1, d3, N3) 격자 전부 → 탱크 used ≤ .95 해법 중 a1·N1 띠가 넓은 것. python t147g_grid.py <in.json> <i> <L> <fuel,...>
import sys, json, copy, numpy as np, t147g_g as g
def runlen(w, ax):  # 축을 따라 이긴 칸이 이어진 길이
    w = np.moveaxis(w, ax, 0); f = np.zeros(w.shape, np.int16); b = f.copy()
    for i in range(len(w)): f[i] = (f[i-1] + 1 if i else 1)*w[i]
    for i in range(len(w)-1, -1, -1): b[i] = (b[i+1] + 1 if i < len(w)-1 else 1)*w[i]
    return np.moveaxis(f + b - w, 0, ax), np.moveaxis(np.minimum(f, b), 0, ax)
def best(l, L, a, d3, n3, top=3, got=False, umax=.95):
    t = g.tk(l); n1 = np.arange(2, t+1); G = np.meshgrid(a, n1, d3, n3, indexing='ij'); w = np.zeros(G[0].size, bool); X = [x.ravel() for x in G]; CH = 400000
    for i in range(0, len(w), CH): s = slice(i, i+CH); q = g.go(l, [L, X[0][s], X[1][s], 0, 0, X[2][s], X[3][s]])[0]; w[s] = (q['res'] == 1) & (q['got'] if got else True)
    w = w.reshape(G[0].shape); (A, As), (N, Ns), (D, Ds), (K, Ks) = [runlen(w, i) for i in range(4)]; sd, sk = d3[1]-d3[0], n3[1]-n3[0]
    v = np.minimum.reduce([A, N, D*sd, K*sk]) + .3*np.minimum.reduce([As, Ns, Ds*sd, Ks*sk]); v = np.where(w & (G[1] + G[3] <= umax*t), v, 0); out = []
    for _ in range(top):
        k = np.unravel_index(np.argmax(v), v.shape)
        if v[k] <= 0: break
        S = [L, int(a[k[0]]), int(n1[k[1]]), 0, 0, int(d3[k[2]]), int(n3[k[3]])]; out.append((round(float(v[k]), 1), S, g.bands(l, S, got=got))); v[max(0, k[0]-3):k[0]+4, max(0, k[1]-3):k[1]+4] = 0
    return round(float(w.mean()), 4), out
if __name__ == '__main__':
    o, l0, S = json.load(open(sys.argv[1]))[int(sys.argv[2])]
    for f in [float(x) for x in sys.argv[4].split(',')]: l = copy.deepcopy(l0); l['fuel'] = f; print(f, g.tk(l), *best(l, int(sys.argv[3]), np.arange(max(0, S[1]-45), S[1]+40), np.arange(0, 110, 5), np.arange(3, 30, 2)), flush=True)
