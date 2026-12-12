# T127b 방 포인트 자리 다듬기: 진입 frame 0 기준 A × N 궤적. 칸마다 "띠 안 덮음 비율"과 "띠 밖 덮음 수".
import sys, numpy as np, sim32, t127b_lay as Y
TF = int(round(Y.TESS_FUEL*60))
As = np.arange(0, 181, 2); Ns = np.arange(1, TF+1)
AA = np.r_[0, np.repeat(As, len(Ns))]; NN = np.r_[0, np.tile(Ns, len(As))]
lay = dict(ship=Y.ENTRY, v0=Y.EVEL, wb=(0, 0, 1152, 648), fuel=TF/60, planets=[dict(p=Y.ROOM_PM, cls=Y.ROOM_CLS)])
o = sim32.run(lay, AA, AA+NN, L=0, maxf=900, trace=True)
tr = o['tr']; xs = np.array([t[0] for t in tr]); ys = np.array([t[1] for t in tr]); T = len(tr)
lim = np.minimum(o['fr'], T)
GX, GY = np.meshgrid(np.arange(60, 1100, 8), np.arange(60, 600, 8), indexing='ij'); GX = GX.ravel(); GY = GY.ravel()
cov = np.zeros((len(AA), len(GX)), bool)
for t in range(T):
    al = t < lim
    d2 = (xs[t][:, None]-GX[None, :])**2 + (ys[t][:, None]-GY[None, :])**2
    cov |= al[:, None] & (d2 < 42**2)
lo, hi, nmin = [int(v) for v in sys.argv[1:4]]
inb = (AA >= lo) & (AA <= hi) & (NN >= nmin); outb = ~((AA >= lo) & (AA <= hi)) & (NN >= int(sys.argv[4]))
inb[0] = False; outb[0] = True
fin = cov[inb].mean(0); fout = cov[outb].sum(0)
bad = cov[0]
sc = np.where((~bad) & (fout == 0), fin, 0)
for c in np.argsort(-sc)[:12]:
    print(int(GX[c]), int(GY[c]), round(float(sc[c]), 3), np.hypot(GX[c]-Y.ROOM_PM[0], GY[c]-Y.ROOM_PM[1]).round())
