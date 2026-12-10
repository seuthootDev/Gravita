# T96o 옛 표 실패 줄 전부(넓힌 맵 W)의 지나간 칸(10px) 수 → 원판(반경 rad) 안에 아무 줄도 안 지나는 깨끗한 자리 지도. 결과 _t96o_occ_W.npz
import sys, numpy as np, t96o as K
W = int(sys.argv[1]) if len(sys.argv) > 1 else 2400
R, r0 = K.old_sets(); idx = np.where(r0['res'] != 1)[0]
l = K.old_lay(); l['wb'] = (0, 0, W, 756); l['G'] = (-9999, -9999)
occ = np.zeros((96, (W+400)//10), np.int64)  # y -80..880, x -80..W+320
for s in range(0, len(idx), 1500):
    q = K.run(l, R[idx[s:s+1500]], trace=True, maxf=3000); tr = np.array([np.stack(t) for t in q['tr']])
    x = tr[:, 0, :]; y = tr[:, 1, :]; ok = np.isfinite(x) & (x > -80) & (x < W+300) & (y > -80) & (y < 870)
    np.add.at(occ, (((y[ok]+80)//10).astype(int), ((x[ok]+80)//10).astype(int)), 1)
np.savez('_t96o_occ_%d.npz' % W, occ=occ)
print('done', occ.shape, (occ > 0).mean())
