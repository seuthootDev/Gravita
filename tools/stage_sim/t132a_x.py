import sys, numpy as np, sim33, t132a_lay as T
def tab(l, A1=30, N1s=range(1, 16), D2=range(-120, 80, 10), N2=range(0, 70), maxf=1600, label=''):
    ex = sim33.run(T.lay(), [A1]*len(list(N1s)), [A1 + n for n in N1s], maxf=1000)['exit_f']
    rows = []
    P = []
    for n1, e in zip(N1s, ex):
        if e < 0: continue
        for d in D2:
            for n2 in N2: P.append((n1, e + d, n2))
    P = np.array(P)
    r = sim33.run(l, np.full(len(P), A1), A1 + P[:, 0], A2=P[:, 1], B2=P[:, 1] + P[:, 2], maxf=maxf)
    W = r['res'] == 1
    print(label, 'WIN', W.sum(), '/', len(P))
    for n1, e in zip(N1s, ex):
        if e < 0: print(' N1', n1, 'no board'); continue
        line = []
        for d in D2:
            m = (P[:, 0] == n1) & (P[:, 1] == e + d)
            ws = P[m & W, 2]
            line.append('%2d-%2d' % (ws.min(), ws.max()) if len(ws) else '  -  ')
        print(' N1 %2d ex %d |' % (n1, e), ' '.join(line))
    return P, r
if __name__ == '__main__':
    tab(T.lay(G=T.G), label='base')
