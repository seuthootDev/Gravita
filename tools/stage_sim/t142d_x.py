# T142d Stage 114 확인(배치 = t142d_lay, sim36). python t142d_x.py m1|m2 [k]|wr <secs>
import sys, importlib, copy, json, time, math, numpy as np, sim36
def Y_():
    import t142d_lay; return importlib.reload(t142d_lay)
A1 = np.arange(0, 61, 2); N1 = np.arange(0, 37, 1)
A2 = np.arange(0, 91, 3); N2 = np.arange(0, 37, 1)
def grid(l, code, A, N, Ls, maxf=1100):
    AA, NN = [g.ravel() for g in np.meshgrid(A, N, indexing='ij')]; R = []; C = []
    for L in Ls:
        o = sim36.run(l, L + AA, L + AA + NN, L=int(L), maxf=int(L) + maxf); R.append(o['res'].reshape(len(A), len(N))); C.append(o['core_f'].reshape(len(A), len(N)))
    return np.array(R) == code, np.array(C)
def m1(step=1):
    Y = Y_(); W, C = grid(Y.main1(room=False), 17, A1, N1, range(0, 240, step), 900); ok = W.any((1, 2))
    print('main1 window %d/%d = %.3f idle core %d' % (ok.sum(), len(ok), ok.mean(), W[:, :, 0].any(1).sum())); print(' ', ''.join('#' if x else '.' for x in ok))
    print(' A', A1[W.any((0, 2))].min(), A1[W.any((0, 2))].max(), 'N', N1[W.any((0, 1))].min(), N1[W.any((0, 1))].max(), 'core_f', C[W].min(), C[W].max())
    return W, C
def m2(k=None, step=2, l=None, quiet=False):
    Y = Y_(); k = Y.ANSWER if k is None else k; l = l or Y.main2(k); W, _ = grid(l, 1, A2, N2, range(0, 720, step)); ok = W.any((1, 2))
    if not quiet:
        print('main2 k%d WIN %d window %.3f idle %d hold %d' % (k, W.sum(), ok.mean(), W[:, :, 0].sum(), W[:, :, -1].sum())); print(' ', ''.join('#' if x else '.' for x in ok[::2]))
        if W.any(): print(' A', A2[W.any((0, 2))].min(), A2[W.any((0, 2))].max(), 'N', N2[W.any((0, 1))].min(), N2[W.any((0, 1))].max())
    return W
def wr(secs, seed=1):
    Y = Y_(); r = np.random.default_rng(seed); t0 = time.time(); got = {0: [], 1: []}; MP = np.array(Y.MAGP['p'])
    WA = m2(quiet=True, step=8)
    while time.time() - t0 < secs:
        k = int(r.integers(0, 2)); ang = r.uniform(0, 2*np.pi); dist = r.uniform(60, 200); p = MP + np.array([np.cos(ang), np.sin(ang)])*dist
        if not (60 < p[0] < 1380 and 60 < p[1] < 700): continue
        if k == 0: Y.WBELT = dict(p=(round(float(p[0]), 1), round(float(p[1]), 1)), size=(round(float(r.uniform(140, 200)), 1), round(float(r.uniform(70, 95)), 1)), ang=round(float(r.uniform(-180, 180)), 1))
        else:
            q = (r.uniform(300, 1300), r.uniform(80, 680)); Y.WORM = [(round(float(p[0]), 1), round(float(p[1]), 1)), (round(float(q[0]), 1), round(float(q[1]), 1))]
            if math.dist(Y.WORM[1], Y.SMBH['p']) < 230 or math.dist(Y.WORM[1], Y.WORM[0]) < 200: continue
        l = Y.main2(k); Wc, _ = grid(l, 1, A2[::2], N2[::2], range(0, 720, 6))
        if Wc.any(): continue
        Wk, _ = grid(l, 1, A2, N2, range(0, 720, 8))   # 고운 격자 다시
        if Wk.any(): continue
        # 요소가 길에 닿는가: 답 이긴 칸 중 이 요소를 더하면 결과가 바뀌는 비율(무엇이든)
        got[k].append((round(float(dist), 1), Y.WBELT if k == 0 else Y.WORM)); got[k].sort(key=lambda x: x[0])
    for k in (0, 1): print(k, len(got[k]), got[k][:4])
    json.dump(got, open('_t142d_wr.json', 'w'), default=float)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'm1': m1()
    elif a[0] == 'm2': m2(int(a[1]) if len(a) > 1 else None)
    elif a[0] == 'wr': wr(float(a[1]), int(a[2]) if len(a) > 2 else 1)
