import t96i as I, numpy as np, sim24 as S
kw = dict(M=(1020, 195), phi=30.68, h=95.09, Lc=404.45, nt=3, nb=4, st=51.4, gx=-19.02)
lay = I.build(**kw); print(lay['G'], lay['wb']); [print(b) for b in lay['refl']]
o = I.old_sets(); A, B, r0 = o['A'], o['B'], o['r0']; w = np.where(r0['res'] == 1)[0]; Bc = np.minimum(B[w], r0['fr'][w])
cn = S.run(lay, A[w], Bc, L=I.LF, maxf=I.LF+3000)
for code in (0, 2, 4):
    ii = np.where(cn['res'] == code)[0][:3]
    for i in ii:
        tr = S.run(lay, [A[w][i]], [Bc[i]], L=I.LF, maxf=I.LF+3000, trace=True)['tr']
        X = np.array([t[0][0] for t in tr]); Y = np.array([t[1][0] for t in tr]); f0 = int(r0['fr'][w][i]) - I.LF
        pts = [(int(X[k]), int(Y[k])) for k in range(f0, len(X), 25)][:16]
        print(code, 'A', A[w][i], 'bounces', cn['bounces'][i], 'entry', (int(X[f0-1]), int(Y[f0-1])), pts)
