import sys, json, numpy as np, sim33, t132f_rs as R
d = json.load(open(sys.argv[1])); i = int(sys.argv[2]); lay = d[i][1]
print(json.dumps(lay)[:900])
res, fz, used = R.ev(lay); W = res == 1; P = R.P
nf = W & (fz == 0)
print('W', W.sum(), 'nofrz', nf.sum())
print('nofrz A rel', np.unique(P[nf, 1], return_counts=True))
print('frz A rel', np.unique(P[W & ~nf, 1], return_counts=True))
print('L win', sorted(set(P[W & ~nf, 0])))
