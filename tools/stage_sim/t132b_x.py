import sys, numpy as np, sim33, t132b_lay as T
l = T.lay()
PER = 2*int(round(T.GEO['flip']*60))
names = {0:'run',1:'WIN',2:'PL',4:'OUT',5:'BH',6:'AST',12:'OUT12',13:'MAX',15:'LAS'}
for L in range(0, PER, 15):
    Ns = [0, 10, 20, 40]
    r = sim33.run(l, [L+10]*4, [L+10+N for N in Ns], L=L, maxf=1400, trace=True)
    X = np.array([t[0] for t in r['tr']]); Y = np.array([t[1] for t in r['tr']])
    out = []
    for i, N in enumerate(Ns):
        k = min(r['fr'][i] - L, len(X)) - 1
        out.append('%d:%s@%d(%d,%d)' % (N, names.get(int(r['res'][i]), r['res'][i]), r['fr'][i], X[k, i], Y[k, i]))
    print(L, ' '.join(out))
