import numpy as np, t132h_s as S, t132h_lay as Y
for wb in [(0,0,1152,648),(0,0,1440,756)]:
    Y.WB = wb; S.setup({}); W0 = S.m2({}, k=-1); W = S.m2({}, k=0)
    print(wb, 'none', W0.sum(), 'ans', W.sum(), 'Lwin', ''.join('#' if x else '.' for x in W.any((1,2))))
    if W0.sum():
        i = np.argwhere(W0)[:5]; print([(S.LS2[a], S.AS[b], S.NS[c]) for a,b,c in i])
