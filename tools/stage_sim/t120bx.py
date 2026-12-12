# T120b 덤프 후보 분석: 연료 고른 뒤 afrac·runlen·출발 창·A/N 띠·레이저 무효·별 없이
import os, sys, json, numpy as np
import t120bg as G
from t111g import circ, bands
STEP = int(os.environ.get('XSTEP', 10))
rows = [json.loads(l) for l in open(sys.argv[1])]
for k, r in enumerate(rows):
    if len(sys.argv) > 2 and str(k) not in sys.argv[2].split(','): continue
    lay = r['lay']; gx, gy = r['G']; PER = lay['turret'][0]['period']; G.Ls = np.arange(0, PER, STEP)
    nf = int(round(lay['fuel']*60)); Ns = np.arange(0, nf + 1)
    AA, NN = np.meshgrid(G.As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel(); sh = (len(G.Ls), len(G.As), len(Ns))
    W = G.exact(lay, (gx, gy), AA, NN).reshape(sh)
    best = None
    for nf2 in range(nf, max(nf//3, 8), -1):
        Wc = W[:, :, :nf2 + 1]; b2 = int(Wc.sum())
        if b2 < 60 or Wc[:, 0, nf2].any() or Wc[:, :, nf2].sum() > 0.1*b2: continue
        fu = int(Wc[:, :, int(np.ceil(0.7*nf2)):int(np.floor(0.95*nf2)) + 1].sum())
        if best is None or fu > best[0]: best = (fu, nf2)
    if best is None: print(k, 'nofuel'); continue
    nf2 = best[1]; W = W[:, :, :nf2 + 1]; cL = W.sum((1, 2))
    Wl = G.exact(G.mag_off(lay), (gx, gy), AA, NN).reshape(sh)[:, :, :nf2 + 1]
    print(k, (gx, gy), 'nf', nf2, 'base', int(W.sum()), 'fu', best[0], 'afr', round(G.afrac(W), 2), 'run', round(G.runlen(W), 1),
          'w0', circ(cL >= 0.3*cL.max())*STEP, 'Lany', circ(W.any((1, 2)))*STEP, 'A', bands(G.As[W.any((0, 2))], G.AST), 'N', bands(Ns[:nf2 + 1][W.any((0, 1))], 1),
          'las', round(Wl.sum()/max(W.sum(), 1), 2), 'dd', r['dd'], flush=True)
