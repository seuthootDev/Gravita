import t96i as I, numpy as np, sim24 as S, time
o = I.old_sets(); r0 = o['r0']; w = np.where(r0['res'] == 1)[0]; Bc = np.minimum(o['B'][w], r0['fr'][w]); g = r0['got'][w]
def m(kw):
    lay = I.build(**kw); cn = S.run(lay, o['A'][w], Bc, L=I.LF, maxf=I.LF+3000); ok = cn['res'] == 1
    sol = S.run(lay, [30, 30], [138, 133], L=I.LF, maxf=3000)
    return round(ok.mean(), 3), round(ok[g].mean(), 3), list(sol['res']), {int(k): int(v) for k, v in zip(*np.unique(cn['res'][g], return_counts=True))}
for lx, ly in ((975, 225), (985, 235), (965, 215), (990, 250)):
    for la in (40, 50, 60):
        for ll in (60, 100):
            print(lx, ly, la, ll, m(dict(I.FIN_KW, nt=3, nb=3, sb=40, lip=(lx, ly, la, ll))), flush=True)
