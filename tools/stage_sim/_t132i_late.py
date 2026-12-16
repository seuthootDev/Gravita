import sys, json, numpy as np, t132i_s as S
for f in sys.argv[1:]:
    l = json.load(open(f)); l.pop('_dn', None)
    ax, res, used, br = S.lattice(l, (6, 3, 8, 3), A2=(200, 700)); W = res == 1; G = W & ~W[..., :1] & ~W[..., -1:]
    up = (br & 1) == 1; dn = (br & 3) == 2; cap = (br & 4) == 4
    print(f, 'W', W.sum(), 'G', G.sum(), 'Gup', (G & up).sum(), 'Gcap', (G & up & cap).sum(), 'Gdn', (G & dn).sum(), 'n2free', round(float(W[..., 0].any(axis=2).sum()/max(W.any(axis=(2, 3)).sum(), 1)), 3), 'hold', round(float(W[..., -1].any(axis=2).sum()/max(W.any(axis=(2, 3)).sum(), 1)), 3))
    for nm, m in (('up', up), ('dn', dn)):
        idx = np.argwhere(G & m)
        if len(idx): print('  ', nm, 'L', sorted(set(ax[0][idx[:, 0]].tolist())), 'N1', sorted(set(ax[1][idx[:, 1]].tolist())), 'A2', sorted(set(ax[2][idx[:, 2]].tolist())), 'N2', sorted(set(ax[3][idx[:, 3]].tolist())))
