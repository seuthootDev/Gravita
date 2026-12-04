import sys, numpy as np, t24map as M
lay = eval(sys.argv[1]); maxf = int(sys.argv[2])
F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]; per = int(round((pu['on']+pu['off'])*60))
Ls = np.arange(0, per, 6); lens = np.arange(0, F+1, 3)
Hn, L, N = M.cells(lay, Ls, lens, maxf=maxf)
on = dict(lay); on['pulsar'] = [dict(pu, on=pu['on']+pu['off'], off=0.0)]
Hon, _, _ = M.cells(on, Ls[:1], lens, maxf=maxf)
Hoff, _, _ = M.cells(lay, Ls[:1], lens, maxf=maxf, pulsar_on_flag=False)
low = N < 0.65*F
lc = Hn[:, :, low].sum(2); hc = Hn[:, :, ~low].sum(2); oo = Hon.any(2) | Hoff.any(2)
for r in range(lc.shape[0]):
    s = ''
    for c in range(lc.shape[1]):
        if oo[r, c]: s += 'o'
        elif lc[r, c] == 0 and hc[r, c] >= 8: s += '#'
        elif lc[r, c] == 0 and hc[r, c] > 0: s += '+'
        elif lc[r, c] > 0: s += '-'
        else: s += '.'
    print('%4d ' % (r*M.CELL) + s)
