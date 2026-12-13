# T128a 별 칸: 본 맵 2 WIN run 중 15~40%만 지나는 칸(행성·달 궤도·출발·Goal에서 떨어짐) → 정확 확인(sim33 star). python t128astar.py
import numpy as np, sim33, t128a_lay as Y
Ls = np.arange(0, 240, 6); As = np.arange(0, 31, 3); Ns = np.arange(8, 49, 2)
lay = Y.main2(0); C = 24; NX, NY = 1152//C, 648//C
vis = np.zeros((NX, NY)); nw = 0; runs = []
for L in Ls:
    AA, NN = [g.ravel() for g in np.meshgrid(As, Ns, indexing='ij')]
    o = sim33.run(lay, L+AA, L+AA+NN, L=int(L), maxf=int(L)+900, trace=True)
    w = np.where(o['res'] == 1)[0]
    tr = o['tr']; xs = np.array([t[0] for t in tr]); ys = np.array([t[1] for t in tr])
    for e in w:
        m = np.zeros((NX, NY), bool); lim = o['fr'][e] - L
        cx = np.clip((xs[:lim, e]//C).astype(int), 0, NX-1); cy = np.clip((ys[:lim, e]//C).astype(int), 0, NY-1); m[cx, cy] = True
        vis += m; nw += 1; runs.append((int(L), int(L+AA[e]), int(NN[e])))
fr = vis/nw
X, Y_ = np.meshgrid((np.arange(NX)+.5)*C, (np.arange(NY)+.5)*C, indexing='ij')
ok = (fr > 0.03) & (fr < 0.2) & (np.hypot(X-Y.G[0], Y_-Y.G[1]) > 90) & (np.hypot(X-Y.SHIP[0], Y_-Y.SHIP[1]) > 150)
ok &= np.abs(np.hypot(X-Y.PS[0], Y_-Y.PS[1]) - Y.MOON2['R']) > 40
ok &= np.hypot(X-Y.PS[0], Y_-Y.PS[1]) > 80
print('wins', nw)
cand = sorted(zip(*np.where(ok)), key=lambda c: -fr[c])
tot = None
for c in cand[::max(1, len(cand)//25)][:25]:
    st = (float(X[c]), float(Y_[c])); g = 0
    for L in Ls[::2]:
        AA, NN = [q.ravel() for q in np.meshgrid(As, Ns, indexing='ij')]
        o = sim33.run(dict(lay, star=st), L+AA, L+AA+NN, L=int(L), maxf=int(L)+900)
        g += int(((o['res'] == 1) & o['got']).sum())
    print(st, 'cell frac %.2f' % fr[c], 'star wins', g, 'of', nw//2, flush=True)
