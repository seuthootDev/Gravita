# T49 큰 맵 공용: 궤적 래스터(칸 24px, 지나감 = 칸 중심에서 dil칸 안). wb = (0,0,W,H).
import numpy as np, sim12 as S
from scipy.ndimage import binary_dilation
CELL = 24


def raster(o, wb, dil=1):
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    nf, n = X.shape; end = np.where(o['fr'] > 0, o['fr']-1, nf)
    alive = np.arange(nf)[:, None] < end[None, :]
    H = np.zeros((wb[3]//CELL+1, wb[2]//CELL+1, n), bool)
    gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
    m = alive & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
    fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], si] = True
    if dil: H = binary_dilation(H, structure=np.ones((3, 3, 1), bool), iterations=dil)
    return H, X, Y, alive


def run_r(lay, A, B, A2=None, B2=None, maxf=900, dil=1, **kw):
    o = S.run(lay, A, B, A2=A2, B2=B2, maxf=maxf, trace=True, **kw)
    H, X, Y, al = raster(o, lay['wb'], dil)
    return o, H, X, Y, al
