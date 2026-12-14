# 최종 배치 표: L(3120 한 바퀴 표본) × N1 × d2 × N2, 끔 비교, 한 번 밀기·방치
import sys, numpy as np, sim33, t132b_lay as T
def grid(l, Ls, N1s=range(0, 25, 2), D2s=range(60, 261, 20), N2s=range(0, 75, 1)):
    out = []
    for L in Ls:
        P = np.array([(L, n1, d2, n2) for n1 in N1s for d2 in D2s for n2 in N2s])
        r = sim33.run(l, L+10+0*P[:, 0], L+10+P[:, 1], A2=L+P[:, 2], B2=L+P[:, 2]+P[:, 3], L=L, maxf=L+1000)
        out.append((P, r['res'], r['used'], r['got']))
    P = np.concatenate([o[0] for o in out]); res = np.concatenate([o[1] for o in out]); used = np.concatenate([o[2] for o in out]); got = np.concatenate([o[3] for o in out])
    return P, res, used, got
if __name__ == '__main__':
    mode = sys.argv[1]; Ls = range(0, 3120, 13)
    if mode == 'off':
        G = T.G
        for nm, l in [('base', T.lay(G=G)), ('margin0', T.lay(G=G, margin=0.0)), ('no laser', T.lay(G=G, laser=None)), ('no geo', T.lay(G=G, geo=None)), ('no bh', T.lay(G=G, bh=None)), ('no big', T.lay(G=G, big=None)), ('no ast', T.lay(G=G, ast=[]))]:
            P, res, used, got = grid(l, Ls, N2s=range(0, 75, 2)); W = res == 1; e = used > 0.995
            print(nm, 'WIN', W.sum(), 'empty', (W & e).sum(), 'okL', len(set(P[W, 0])), '/', len(Ls), 'codes', dict(zip(*np.unique(res, return_counts=True))), flush=True)
    if mode == 'single':
        l = T.lay(G=T.G); tot = 0; idle = 0
        for L in range(0, 3120, 7):
            A = np.repeat(np.arange(L, L+260, 3), 38); N = np.tile(np.arange(0, 76, 2), len(range(L, L+260, 3)))
            r = sim33.run(l, A, A+N, L=L, maxf=L+1000); w = r['res'] == 1
            tot += int(w.sum())
            if w.any() and len(sys.argv) > 2: print('L', L, int(w.sum()), sorted(set(N[w])), sorted(set(A[w]-L))[:4])
            idle += sim33.run(l, [L], [L], L=L, maxf=L+1000)['res'][0] == 1
        print('single wins', tot, 'idle wins', idle)
