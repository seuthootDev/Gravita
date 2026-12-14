import sys, numpy as np, sim33, t132a_lay as T
PER = int(round(T.PULSAR['on']*60)) + int(round(T.PULSAR['off']*60))
def two(l, Ls, d1s, N1s, N2s, maxf=1700):
    P = np.array([(L, d, n1, n2) for L in Ls for d in d1s for n1 in N1s for n2 in N2s])
    out_r = None; res = np.zeros(len(P), int); fr = np.zeros(len(P), int); used = np.zeros(len(P)); got = np.zeros(len(P), bool)
    for L in Ls:
        m = P[:, 0] == L
        A = L + P[m, 1]; B = A + P[m, 2]
        b = sim33.run(l, A, B, L=L, maxf=maxf)['board_f']
        st = np.where(b >= 0, b + 30, maxf + 10)
        r = sim33.run(l, A, B, A2=st, B2=st + P[m, 3], L=L, maxf=maxf)
        res[m] = r['res']; fr[m] = r['fr']; used[m] = r['used']; got[m] = r['got']
    return P, res, fr, used, got
if __name__ == '__main__':
    mode = sys.argv[1]
    l = T.lay(G=T.G)
    if mode == 'L':
        P, res, fr, used, got = two(l, range(0, PER), [30], [4, 6, 8, 10], range(25, 60))
        W = res == 1
        okL = [L for L in range(PER) if W[P[:, 0] == L].any()]
        print('PER', PER, 'L wins', len(okL), okL)
    if mode == 'single':
        for L in range(0, PER, 2):
            A = np.repeat(np.arange(L, L + 150, 2), 73); N = np.tile(np.arange(0, 73), 75)
            r = sim33.run(l, A, A + N, L=L, maxf=1700)
            w = r['res'] == 1
            if w.any(): print('L', L, 'single wins', int(w.sum()), sorted(set(N[w])), sorted(set(A[w] - L))[:10])
            i = sim33.run(l, [L], [L], L=L, maxf=1700)
            if i['res'][0] == 1: print('L', L, 'IDLE WIN')
        print('single done')
    if mode == 'tab':
        L = int(sys.argv[2])
        P, res, fr, used, got = two(l, [L], range(0, 130, 10), range(0, 20), range(0, 73))
        W = res == 1
        for n1 in range(20):
            ws = P[W & (P[:, 2] == n1)]
            if len(ws): print('  N1 %2d' % n1, ' '.join('%d:%d-%d' % (d, ws[ws[:, 1] == d, 3].min(), ws[ws[:, 1] == d, 3].max()) for d in sorted(set(ws[:, 1]))))
        print('WIN', W.sum(), 'star', got[W].sum(), 'used', np.round(np.percentile(used[W], [0, 50, 100]), 2))
