# T120b 후보 지도: L마다 이기는 A 띠·N 띠(연료 nf2)
import os, sys, json, numpy as np
import t120bg as G
from t111g import bands
r = [json.loads(l) for l in open(sys.argv[1])][int(sys.argv[2])]; nf2 = int(sys.argv[3]); STEP = int(os.environ.get('XSTEP', 10))
lay = r['lay']; lay['fuel'] = round(nf2/60, 4); gx, gy = r['G']; PER = lay['turret'][0]['period']; G.Ls = np.arange(0, PER, STEP)
Ns = np.arange(0, nf2 + 1); AA, NN = np.meshgrid(G.As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
W = G.exact(lay, (gx, gy), AA, NN).reshape(len(G.Ls), len(G.As), len(Ns))
for i, L in enumerate(G.Ls):
    if W[i].any():
        print(L, 'A', bands(G.As[W[i].any(1)], G.AST), ' '.join(f'{a}:{bands(Ns[W[i, j]], 1)}' for j, a in enumerate(G.As) if W[i, j].any() and j % 3 == 0))
print('idle', W[:, :, 0].sum(), 'hold', W[:, :, -1].sum(), 'hold A0', W[:, 0, -1].sum())
