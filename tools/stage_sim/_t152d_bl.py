import sys, json, numpy as np, t152d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]
for m, f in ((0, l['fuel']), (1, l['tf'])):
    Ls = np.arange(0, g.PER, 2); a, n = [x.ravel() for x in np.meshgrid(np.arange(0, 151, 3), np.arange(2, int(round(f*60)) + 1, 2))]
    rs = g.go(l, g.fl_((Ls, a, n, a*0, a*0)), m)['res'].reshape(len(Ls), -1)
    for i, k in np.argwhere(rs == 1):
        q, T = g.xy(l, [int(Ls[i]), int(a[k]), int(n[k]), 0, 0], m); print(m, Ls[i], a[k], n[k], 'len', len(T), 'pts', [tuple(int(v) for v in T[j, :2]) for j in range(0, len(T), max(1, len(T)//8))])
q, T = g.xy(l, S); print('sol', S, [tuple(int(v) for v in T[j, :2]) for j in range(0, len(T), max(1, len(T)//8))])
print('G', l['G'], 'turrets', [(t['kind'], t['p'], t['aim'], t['reach'], t['phase']) for t in l['turret']], 'planets', l['planets'], 'O', l['O_'])
