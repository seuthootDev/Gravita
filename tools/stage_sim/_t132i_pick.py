import sys, json, numpy as np, t132i_s as S
l = json.load(open(sys.argv[1])); ax, res, used, br = S.lattice(l); W = res == 1; C = S.core(W)
out = []
for nm, m in (('up', (br & 5) == 5), ('upnc', ((br & 1) == 1) & ((br & 4) == 0) & ((br & 2) == 0)), ('dn', (br & 3) == 2), ('none', (br & 3) == 0)):
    idx = np.argwhere(C & m)
    if not len(idx): idx = np.argwhere(W & m)
    if not len(idx): print(nm, 0); continue
    i = idx[len(idx)//2]; v = [int(ax[k][i[k]]) for k in range(4)]; out.append(v)
    print(nm, int((W & m).sum()), v, 'L wins', sorted(set(int(ax[0][j]) for j in np.argwhere(W & m)[:, 0])))
print(json.dumps(out))
