# T40 진단: t40s 거름 단계별 통과 칸 수(배치마다). python t40d.py seed n
import sys, numpy as np, t40s as T, sim11 as S
from scipy.ndimage import binary_dilation
rng = np.random.default_rng(int(sys.argv[1]))
for k in range(int(sys.argv[2])):
    lay = T.gen(rng); F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]; per = int(round((pu['on']+pu['off'])*60))
    Ls = np.arange(0, per, T.LS); lens = np.array(sorted(set(list(range(0, F+1, T.NS)) + [F])))
    H = T.raster(lay, Ls, lens); Hoff = binary_dilation(T.raster(lay, Ls[:1], lens, pulsar_on_flag=False).any((2, 3)), iterations=2)
    c = np.zeros(H.shape[:3], int); run = np.zeros(H.shape[:3], bool)
    for j in range(len(lens)-1): c = np.where(H[:, :, :, j], c+1, 0); run |= c >= 10
    good = run | H[:, :, :, -1]; idle0 = H[:, :, :, 0].any(2); anyW = H.any(3)
    ys, xs = np.mgrid[0:H.shape[0], 0:H.shape[1]] * T.CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 560) & ~((xs < 400) & (ys < 120)) & ~((xs > 640) & (ys > 430)) & ~Hoff
    ok &= np.hypot(xs-pu['p'][0], ys-pu['p'][1]) > 110; ok &= np.hypot(xs-lay['ship'][0], ys-lay['ship'][1]) > 250
    a = b = cc = 0; bw = 0
    for gy, gx in zip(*np.nonzero(ok)):
        w, _ = T.cyc_runs(good[gy, gx])
        if w*T.LS < 100: continue
        a += 1
        if idle0[gy, gx]: continue
        b += 1; gap, _ = T.cyc_runs(~anyW[gy, gx])
        if gap*T.LS >= 40: cc += 1; bw = max(bw, w*T.LS)
    print(k, 'win>=100', a, 'noidle', b, 'gap40', cc, bw, lay['pulsar'][0]['on'], lay['pulsar'][0]['off'], lay['fuel'], flush=True)
