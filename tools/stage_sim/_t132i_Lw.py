import sys, json, numpy as np, t132i_s as S
l = json.load(open(sys.argv[1])); st = (3, 4, 16, 4)
ax, res, used, br = S.lattice(l, st); W = res == 1
up = (W & ((br & 1) == 1)).any(axis=(1, 2, 3)); dn = (W & ((br & 3) == 2)).any(axis=(1, 2, 3)); no = (W & ((br & 3) == 0)).any(axis=(1, 2, 3))
print('P', S.per(l), 'flip', l['geo'][0]['flip'])
print(''.join('U' if u and not d else 'D' if d and not u else 'B' if u and d else ('n' if o else '.') for u, d, o in zip(up, dn, no)))
print('Lw', round(W.any(axis=(1, 2, 3)).mean(), 3), 'up', round(up.mean(), 3), 'dn', round(dn.mean(), 3))
