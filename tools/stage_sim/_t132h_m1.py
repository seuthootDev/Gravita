import sys, json, numpy as np, t132h_s as S
c = json.load(open(sys.argv[1])); w, cf = S.m1(c)
print(''.join('#' if x else '.' for x in w)); print('core_f-L', sorted(set((cf-S.LS1)[w].tolist())))
W = S.m2(c); print('m2 L', ''.join('#' if x else '.' for x in W.any((1,2))), W.sum())
for i,L in enumerate(S.LS2):
    if W[i].any(): print(' L%3d'%L, 'A', S.AS[W[i].any(1)].min(), S.AS[W[i].any(1)].max(), 'N', S.NS[W[i].any(0)].min(), S.NS[W[i].any(0)].max(), 'hold', W[i][:,-1].sum(), W[i].sum())
