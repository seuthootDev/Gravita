import sys, json, copy, numpy as np, t158d_g as g, t158d_g3 as g3
l = json.load(open(sys.argv[1]))[int(sys.argv[2])]; Am = l['_nm'][4]
if len(sys.argv) > 4: l['G'] = (l['G'][0] + float(sys.argv[3]), l['G'][1] + float(sys.argv[4]))
t = g.tk(l, 3); Ls = np.arange(0, g.PER, 8); As = np.arange(0, Am, 10); Ns = np.r_[0, np.arange(3, t + 1, 4)]
for nm, ll, kw in (('noW', g3.nowo(l), {}), ('noB', l, dict(elB=None))):
    G = g3.grid3(ll, Am, **kw)
    for a, b, c in np.argwhere(G):
        X = [[Ls[a]], [As[b]], [Ns[c]]]; full = g.go(l, X, 3, 1100); q = g.go(ll, X, 3, 1100, trace=True, **kw)
        tr = g.trc(q); sp = np.hypot(tr[:, 2], tr[:, 3])
        print(nm, 'LAN', Ls[a], As[b], Ns[c], 'full res', full['res'][0], 'fr', q['fr'][0], 'path pts', tr[::60, :2].round().astype(int).tolist())
