# T96o 넓힌 맵의 흘러가는 옛 줄 지도: 점마다 반경 rad 안을 지나는 줄 수(입구·Goal 자리 고르기). 결과 _t96o_dmap.npz
import sys, numpy as np, t96o as K
W = int(sys.argv[1]) if len(sys.argv) > 1 else 2400
d = K.drift_rows(W, 756); l = K.old_lay(); l['wb'] = (0, 0, W, 756); l['G'] = (-9999, -9999)
xs = np.arange(1100, W, 20); ys = np.arange(0, 757, 20); M = np.zeros((len(ys), len(xs)), int); MP = np.zeros_like(M)
for s in range(0, len(d), 500):
    q = K.run(l, d[s:s+500], trace=True, maxf=3000); tr = np.array([np.stack(t) for t in q['tr']])
    for k in range(tr.shape[2]):
        x = tr[::2, 0, k]; y = tr[::2, 1, k]; m = (x > 1050) & (x < W+50) & (y > -50) & (y < 806); x = x[m]; y = y[m]
        if not len(x): continue
        D = np.hypot(x[None, None, :] - xs[None, :, None], y[None, None, :] - ys[:, None, None]).min(2)
        M += D < 45; MP += D < 150
np.savez('_t96o_dmap.npz', M=M, MP=MP, xs=xs, ys=ys)
np.set_printoptions(linewidth=300)
print('rows', len(d)); print('M (pass within 45), every 40px'); print(M[::2, ::2])
