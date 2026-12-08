# T66 흐름 값 훑기: python t66q.py u D k pair  (ph는 0..D/u 6단계)
import sys, numpy as np
from t66m import lane, measure
from t40 import runs, longest
u, D, k, pair = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), eval(sys.argv[4])
base = dict(ship=(100,470), v0=(200,0), fuel=2.0, G=(888,588), rail=[dict(pts=[(220,470),(400,380),(560,250),(760,190),(940,240),(1010,340),(960,440)])], planets=[dict(p=(740,450),cls=1)])
per = D/u
for ph in np.arange(0, per, per/4):
    lay = dict(base, ast=lane(330, u, D, k, x0=1300 - k*D if u > 0 else 1300, pair=pair, ph=ph))
    m = measure(lay, 0, int(per*60*2)+40, 3, maxf=700)
    Ls, W, gl = m['Ls'], m['W'], m['gl']
    early = int(W[Ls <= 30].sum()); lg = longest(Ls, gl)
    holdshare = float(W[gl, -1].mean()) if gl.any() else 0
    nb = [int(W[i].sum()) for i in range(len(Ls)) if gl[i]]
    print(f'u{u} D{D} pair{pair} ph{ph:.2f} early{early} good {runs(Ls, gl)} longest {lg} goodfrac {gl.mean():.2f} holdshare {holdshare:.2f} winN med {int(np.median(nb)) if nb else 0}', flush=True)
