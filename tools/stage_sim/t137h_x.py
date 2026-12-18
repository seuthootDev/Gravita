# T137h Stage 108 확인(배치 = t137h_lay, sim35). python t137h_x.py m1|m2|wr <secs>|sum|ev
import sys, importlib, copy, json, time, numpy as np, sim35
CODE = {0: 'run', 1: 'WIN', 2: 'PLANET', 3: 'MOON', 4: 'MAP_OUT', 5: 'BH', 6: 'HAZ', 8: 'HEAT', 15: 'LASER', 16: 'POINT', 17: 'CORE'}
PER = 240
def Y_():
    import t137h_lay; return importlib.reload(t137h_lay)
A1 = np.arange(0, 121, 2); N1 = np.arange(0, 33, 1)
def grid(l, code, A, N, Ls=range(0, PER), maxf=1300):
    AA, NN = [g.ravel() for g in np.meshgrid(A, N, indexing='ij')]; R = []; C = []
    for L in Ls:
        o = sim35.run(l, L + AA, L + AA + NN, L=int(L), maxf=int(L) + maxf); R.append(o['res'].reshape(len(A), len(N))); C.append(o['core_f'].reshape(len(A), len(N)))
    return np.array(R) == code, np.array(C)
def m1(step=1):
    Y = Y_(); W, C = grid(Y.main1(room=False), 17, A1, N1, range(0, PER, step)); ok = W.any((1, 2))
    print('main1 window %d/%d = %.3f idle core %d' % (ok.sum(), len(ok), ok.mean(), W[:, :, 0].any(1).sum())); print(' ', ''.join('#' if x else '.' for x in ok))
    print(' A', A1[W.any((0, 2))].min(), A1[W.any((0, 2))].max(), 'N', N1[W.any((0, 1))].min(), N1[W.any((0, 1))].max(), 'core_f', C[W].min(), C[W].max())
    return W, C
A2 = np.arange(0, 151, 2); N2 = np.arange(0, 30, 1)
def m2(k=None, step=1, l=None):
    Y = Y_(); k = Y.ANSWER if k is None else k; l = l or Y.main2(k); W, _ = grid(l, 1, A2, N2, range(0, PER, step), maxf=1500); ok = W.any((1, 2))
    print('main2 k%d WIN %d window %.3f idle %d hold %d' % (k, W.sum(), ok.mean(), W[:, :, 0].sum(), W[:, :, -1].sum())); print(' ', ''.join('#' if x else '.' for x in ok))
    if W.any(): print(' A', A2[W.any((0, 2))].min(), A2[W.any((0, 2))].max(), 'N', N2[W.any((0, 1))].min(), N2[W.any((0, 1))].max())
    return W
def wr(secs):
    Y = Y_(); r = np.random.default_rng(1); WE = np.array(Y.WORM[0]); t0 = time.time(); got = {0: [], 1: []}
    l0 = Y.main1(room=False); o = sim35.run(l0, [250], [272], L=0, maxf=1200, trace=True)  # 표본 길(대략)
    while time.time() - t0 < secs:
        k = int(r.integers(0, 2)); ang = r.uniform(0, 2*np.pi); dist = r.uniform(70, 170)
        p = WE + np.array([np.cos(ang), np.sin(ang)])*dist
        if k == 0: Y.MAGP = dict(p=(round(float(p[0]), 1), round(float(p[1]), 1)), cls=int(r.integers(0, 2)), ab='mag', spin=int(r.choice([-1, 1])))
        else: Y.WBELT = dict(p=(round(float(p[0]), 1), round(float(p[1]), 1)), size=(round(float(r.uniform(140, 200)), 1), round(float(r.uniform(70, 95)), 1)), ang=round(float(r.uniform(-180, 180)), 1))
        l = Y.main2(k); Wc, _ = grid(l, 1, A2[::3], N2[::2], range(0, PER, 6), maxf=1500)
        if Wc.any(): continue
        # 길에 닿는가(요소가 판단에 보임): 답 해법 근처 칸에서 결과가 바뀌는 비율
        lA = Y.main2(Y.ANSWER); lA['worm'] = []; lk = copy.deepcopy(l)
        AA, NN = [g.ravel() for g in np.meshgrid(A2[::6], N2[::3], indexing='ij')]; ch = 0; tot = 0
        for L in range(0, PER, 24):
            a = sim35.run(lA, L + AA, L + AA + NN, L=L, maxf=L + 1500)['fr']; b = sim35.run(lk, L + AA, L + AA + NN, L=L, maxf=L + 1500)['fr']; ch += (a != b).sum(); tot += len(a)
        got[k].append((round(ch/tot, 3), Y.MAGP if k == 0 else Y.WBELT)); got[k].sort(key=lambda x: -x[0])
    for k in (0, 1): print(k, got[k][:4])
    json.dump(got, open('_t137h_wr.json', 'w'), default=float)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'm1': m1()
    elif a[0] == 'm2': m2(int(a[1]) if len(a) > 1 else None)
    elif a[0] == 'wr': wr(float(a[1]))
