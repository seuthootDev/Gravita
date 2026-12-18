# T137h 해법 고르기: ① 테서랙트(본 맵 1 L·A1·N1 깊이 × 방 ◆ 띠) ② 본 맵 2(L·A·N 깊이). sim35, 배치 = t137h_lay.
import sys, json, numpy as np, sim35, t137h_lay as Y, t137h_x as X, t137h_join as J
from scipy.ndimage import distance_transform_edt as edt
X.Y_ = lambda: Y
def tess():
    W, C = X.grid(Y.main1(room=False), 17, X.A1, X.N1, range(0, 240))
    d = dict(cfg=dict(entry=Y.ROOM['entry'], vel=Y.ROOM['vel'], pc=Y.ROOM['pc'], pcls=Y.ROOM['pcls'], moons=Y.ROOM['moons']), w1=Y.PTS_L[0], w2=Y.PTS_L[1], ans=Y.PTS_L[2])
    TF = int(round(Y.TESS_FUEL*60)); T = J.pt_table(d, 0, NF=TF)
    ok = np.zeros_like(W); bw = np.zeros(W.shape, int); n2 = np.zeros(W.shape, int)
    for i, a, n in zip(*np.nonzero(W)):
        E = int(C[i, a, n]) % 240; rem = TF - int(X.N1[n]); band = np.flatnonzero(T[E, :rem + 1] == 2)
        if len(band): ok[i, a, n] = True; bw[i, a, n] = len(band); n2[i, a, n] = int(np.median(band))
    D = edt(np.pad(ok, 1), sampling=(1, 2, 1))[1:-1, 1:-1, 1:-1]; sc = np.minimum(D, 12) * np.minimum(bw, 10)
    k = np.unravel_index(np.argmax(sc), sc.shape); L, A1, N1 = int(k[0]), int(X.A1[k[1]]), int(X.N1[k[2]]); c = int(C[k])
    print('tess window', ok.any((1, 2)).mean(), 'pick L', L, 'A1', A1, 'N1', N1, 'depth', D[k], 'room band', bw[k], 'N2', n2[k], 'core', c, 'E%240', c % 240)
    o = sim35.run(Y.main1(), [L + A1], [L + A1 + N1], A2=[c], B2=[c + n2[k]], L=L, maxf=c + 900)
    print(' full run', X.CODE[int(o['res'][0])], 'pt', int(o['pt'][0]), 'pt_f', int(o['pt_f'][0]), 'fuel_left %.3f' % o['fuel'][0])
    return L, A1, N1, int(n2[k])
def main2():
    W, _ = X.grid(Y.main2(), 1, X.A2, X.N2, range(0, 240), maxf=1500)
    D = edt(np.pad(W, 1), sampling=(1, 2, 1))[1:-1, 1:-1, 1:-1]; k = np.unravel_index(np.argmax(D), D.shape)
    L, A, N = int(k[0]), int(X.A2[k[1]]), int(X.N2[k[2]]); print('main2 pick L', L, 'A', A, 'N', N, 'depth', D[k])
    np.save('_t137h_m2W.npy', W); return L, A, N
if __name__ == '__main__':
    print(tess()); print(main2())
