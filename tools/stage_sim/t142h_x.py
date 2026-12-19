# T142h Stage 118 확인(배치 = t142h_lay, sim37). python t142h_x.py m1 | m2 [k] | full | wr <secs>
import sys, importlib, json, time, math, numpy as np, sim37
def Y_():
    import t142h_lay; return importlib.reload(t142h_lay)
A1 = np.arange(0, 61, 2); N1 = np.arange(0, 61, 1)
A2 = np.arange(0, 91, 2); N2 = np.arange(0, 49, 1)
def grid(l, code, A, N, Ls, maxf=1100, out='res'):
    AA, NN = [x.ravel() for x in np.meshgrid(A, N, indexing='ij')]; R = []; C = []
    for L in Ls:
        o = sim37.run(l, L + AA, L + AA + NN, L=int(L), maxf=int(L) + maxf); R.append(o['res'].reshape(len(A), len(N))); C.append(o['core_f'].reshape(len(A), len(N)))
    return np.array(R) == code, np.array(C)
def m1(step=1, quiet=False, **kw):
    Y = Y_(); W, C = grid(Y.main1(room=False, **kw), 17, A1, N1, range(0, 360, step), 900); ok = W.any((1, 2))
    if not quiet:
        print('main1 window %d/%d = %.3f idle core %d cells %d' % (ok.sum(), len(ok), ok.mean(), W[:, :, 0].any(1).sum(), W.sum())); print(' ', ''.join('#' if x else '.' for x in ok[::2]))
        if W.any(): print(' A', A1[W.any((0, 2))].min(), A1[W.any((0, 2))].max(), 'N', N1[W.any((0, 1))].min(), N1[W.any((0, 1))].max(), 'core_f', C[W].min(), C[W].max())
    return W, C
def m2(k=None, step=2, quiet=False, l=None, **kw):
    Y = Y_(); k = Y.ANSWER if k is None else k; l = l or Y.main2(k, **kw); W, _ = grid(l, 1, A2, N2, range(0, 360, step)); ok = W.any((1, 2))
    if not quiet:
        print('main2 k%d WIN %d window %.3f idle %d' % (k, W.sum(), ok.mean(), W[:, :, 0].any(1).sum())); print(' ', ''.join('#' if x else '.' for x in ok[::2]))
        if W.any(): print(' A', A2[W.any((0, 2))].min(), A2[W.any((0, 2))].max(), 'N', N2[W.any((0, 1))].min(), N2[W.any((0, 1))].max())
    return W
def full(step=2, RA=20):
    """본 맵 1 + 방: 칸(L, A1, N1)마다 방 밀기 N 0..남은 탱크 → 닿은 포인트 표."""
    Y = Y_(); l = Y.main1(); W, C = m1(step, quiet=True); TF = 60; cnt = {0: 0, 1: 0, 2: 0}; okL = set(); ex = None
    Li, Ai, Ni = np.nonzero(W)
    for q in range(0, len(Li), 3):
        L = int(Li[q]*step); a = int(A1[Ai[q]]); n = int(N1[Ni[q]]); cf = int(C[Li[q], Ai[q], Ni[q]]); rem = TF - n
        Ns = np.arange(0, rem + 1); A = np.full(len(Ns), L + a); B = A + n
        o = sim37.run(l, A, B, L=L, maxf=cf + 900, A2=cf + RA + 0*Ns, B2=cf + RA + Ns)
        for p in (0, 1, 2):
            if ((o['res'] == 16) & (o['pt'] == p)).any(): cnt[p] += 1
        if ((o['res'] == 16) & (o['pt'] == 2)).any():
            okL.add(L)
            if ex is None: j = np.nonzero((o['res'] == 16) & (o['pt'] == 2))[0]; ex = (L, a, n, cf, [int(Ns[x]) for x in j])
    print('full cells(1/3) pts', cnt, 'diamond L window %.3f' % (len(okL)/(360/step)), 'ex', ex)
def wr(secs, seed=1):
    Y = Y_(); r = np.random.default_rng(seed); t0 = time.time(); got = {0: [], 1: []}; WP = np.array(Y.WBELT['p'])
    while time.time() - t0 < secs:
        k = int(r.integers(0, 2)); ang = r.uniform(0, 2*np.pi); dist = r.uniform(70, 220); p = WP + np.array([np.cos(ang), np.sin(ang)])*dist
        if not (70 < p[0] < 1530 and 70 < p[1] < 686): continue
        P = (round(float(p[0]), 1), round(float(p[1]), 1))
        if math.dist(P, Y.FRB['p']) < 120 or math.dist(P, Y.REFL['p']) < 110 or math.dist(P, Y.G) < 110 or math.dist(P, Y.HURR['p']) < Y.STORM['R'] + 60: continue
        if k == 0: Y.MAGP = dict(p=P, cls=int(r.integers(0, 2)), ab='mag', spin=int(r.choice([-1, 1])))
        else: Y.OREF = dict(p=P, ang=round(float(r.uniform(0, np.pi)), 4), len=round(float(r.uniform(90, 130)), 1))
        l = Y.main2(k); el = Y.MAGP if k == 0 else Y.OREF
        if m2(k, step=6, quiet=True, l=l).any(): continue
        if m2(k, step=2, quiet=True, l=l).any(): continue
        Y = Y_()
        got[k].append((round(float(dist), 1), el)); got[k].sort(key=lambda x: x[0])
    for k in (0, 1): print(k, len(got[k]), got[k][:4])
    json.dump(got, open('_t142h_wr.json', 'w'), default=float)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'm1': W, C = m1(); np.savez('_t142h_m1.npz', W=W, C=C)
    elif a[0] == 'm2': m2(int(a[1]) if len(a) > 1 else None)
    elif a[0] == 'full': full()
    elif a[0] == 'wr': wr(float(a[1]), int(a[2]) if len(a) > 2 else 1)
