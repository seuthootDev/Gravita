import sys, json, numpy as np, t132i_s as S
l = json.load(open(sys.argv[1])); ax, res, used, br = S.lattice(l); W = res == 1
G = W & ~W[..., :1] & ~W[..., -1:]; out = []
for nm, m in (('gup', (br & 5) == 5), ('gdn', (br & 3) == 2)):
    idx = np.argwhere(G & m)
    if not len(idx): continue
    i = idx[len(idx)//2]; v = [int(ax[k][i[k]]) for k in range(4)]; out += [v, v[:3] + [0], v[:3] + [int(ax[3][-1])]]
    print(nm, v, 'Ls', sorted(set(int(ax[0][j]) for j in idx[:, 0])), 'N1s', sorted(set(int(ax[1][j]) for j in idx[:, 1])), 'A2s', sorted(set(int(ax[2][j]) for j in idx[:, 2]))[:12], 'N2', sorted(set(int(ax[3][j]) for j in idx[:, 3])))
print(json.dumps(out))
