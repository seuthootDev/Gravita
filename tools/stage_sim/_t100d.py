import os, json, numpy as np, sim23 as S
LAY = json.loads(os.environ['T100']); NF = int(round(LAY['fuel']*60)); L = int(os.environ.get('L0', 0))
As = np.arange(int(os.environ.get("A0", 70)), int(os.environ.get("A1", 125))); Ns = np.arange(0, NF+1); AA, NN = (v.ravel() for v in np.meshgrid(As, Ns, indexing='ij'))
o = S.run(LAY, AA, AA+NN, L=0, maxf=900, trace=True, shift=np.full(len(AA), L))
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); fr = o['fr']
m = LAY['planets'][1]['p']; d = np.hypot(X-m[0], Y-m[1]); alive = np.arange(len(X))[:, None] < np.where(fr > 0, fr-1, 10**6)[None, :]
dmin = np.where(alive, d, 1e9).min(0); W = o['res'] == 1
print('wins', W.sum(), 'dmin of wins pct', np.percentile(dmin[W], [0, 10, 50, 90, 100]).round(1), 'used', np.percentile(o['used'][W], [0, 50, 90, 100]).round(2))
for a in range(As[0], As[-1]+1, 4):
    w = W & (AA == a)
    if w.any(): print(a, 'N', NN[w].min(), NN[w].max(), 'dmin', dmin[w].min().round(), dmin[w].max().round())
