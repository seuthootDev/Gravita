# 후보 배치 자세히: L 전부 × N1 × d2 × N2 WIN 표 + 한 번 밀기·방치
import sys, numpy as np, sim33, t132b_lay as T
def ev(l, PER, d1=10, N1s=range(0, 41, 2), D2s=(150, 180, 210, 240, 270), N2s=range(0, 97, 3), Lstep=3, maxf=1300, verbose=True):
    Ls = range(0, PER, Lstep)
    P = np.array([(L, n1, d2, n2) for L in Ls for n1 in N1s for d2 in D2s for n2 in N2s])
    res = np.zeros(len(P), int); got = np.zeros(len(P), bool); used = np.zeros(len(P))
    for L in Ls:
        m = P[:, 0] == L; q = P[m]
        r = sim33.run(l, np.full(len(q), L+d1), L+d1+q[:, 1], A2=L+q[:, 2], B2=L+q[:, 2]+q[:, 3], L=L, maxf=maxf)
        res[m] = r['res']; got[m] = r['got']; used[m] = r['used']
    W = res == 1
    okL = sorted(set(P[W, 0]))
    if verbose:
        print('PER', PER, 'okL %d/%d' % (len(okL), len(Ls)), okL)
        print('N1 per L', {L: sorted(set(P[W & (P[:, 0] == L), 1])) for L in okL[::max(1, len(okL)//6)]})
        print('N2 range', P[W, 3].min() if W.any() else None, P[W, 3].max() if W.any() else None, 'N2=0 wins', int((W & (P[:, 3] == 0)).sum()), 'WIN', int(W.sum()), 'star', int(got[W].sum()))
        for L in okL[::max(1, len(okL)//5)]:
            for d2 in D2s:
                mm = W & (P[:, 0] == L) & (P[:, 2] == d2)
                if mm.any(): print('  L', L, 'd2', d2, ' '.join('%d:%d-%d' % (n1, P[mm & (P[:, 1] == n1), 3].min(), P[mm & (P[:, 1] == n1), 3].max()) for n1 in sorted(set(P[mm, 1]))))
        if W.any(): print('used', np.round(np.percentile(used[W], [0, 50, 100]), 2))
    return P, res, got, used
def single(l, PER, Lstep=2, maxA=200, maxN=120, maxf=1300):
    tot = 0; idle = 0
    for L in range(0, PER, Lstep):
        A = np.repeat(np.arange(L, L+maxA, 3), maxN//2); N = np.tile(np.arange(0, maxN, 2), len(range(L, L+maxA, 3)))
        r = sim33.run(l, A, A+N, L=L, maxf=maxf); w = r['res'] == 1
        if w.any(): tot += int(w.sum()); print('  single L', L, int(w.sum()), 'N', sorted(set(N[w]))[:6], '..', sorted(set(N[w]))[-3:], 'A-L', sorted(set(A[w]-L))[:5])
        if sim33.run(l, [L], [L], L=L, maxf=maxf)['res'][0] == 1: idle += 1
    print('single total', tot, 'idle wins', idle)
