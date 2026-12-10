# T96o 점 격자마다 옛 실패 줄(넓힌 맵, 피날레 없음) 중 반경 rad 안을 지나는 줄 수. 결과 _t96o_cnt.npz (xs, ys, N)
import sys, numpy as np, t96o as K
W = 2400; rad = float(sys.argv[1]) if len(sys.argv) > 1 else 40
R, r0 = K.old_sets(); idx = np.where(r0['res'] != 1)[0]
l = K.old_lay(); l['wb'] = (0, 0, W, 756); l['G'] = (-9999, -9999)
xs = np.arange(1000, 2400, 20); ys = np.arange(20, 750, 20); N = np.zeros((len(ys), len(xs)), int)
k = int(np.ceil(rad/20))
for s in range(0, len(idx), 1500):
    q = K.run(l, R[idx[s:s+1500]], trace=True, maxf=3000); tr = np.array([np.stack(t) for t in q['tr']])
    for j in range(tr.shape[2]):
        x = tr[::2, 0, j]; y = tr[::2, 1, j]; m = (x > 960) & (x < 2440) & (y > -20) & (y < 790)
        if not m.any(): continue
        x = x[m]; y = y[m]; hit = np.zeros(N.shape, bool)
        ci = np.round((x-1000)/20).astype(int); ri = np.round((y-20)/20).astype(int)
        for dr in range(-k-1, k+2):
            for dc in range(-k-1, k+2):
                rr = ri+dr; cc = ci+dc; ok = (rr >= 0) & (rr < len(ys)) & (cc >= 0) & (cc < len(xs))
                rr = rr[ok]; cc = cc[ok]; d = np.hypot(x[ok]-xs[cc], y[ok]-ys[rr]); g = d < rad
                hit[rr[g], cc[g]] = True
        N += hit
np.savez('_t96o_cnt.npz', xs=xs, ys=ys, N=N)
print('min', N.min(), 'zeros', int((N == 0).sum()))
