# T96p 아래 띠(y 760..960) 격자 점마다 옛 실패 줄(기본+약화 표, 새 배치·Goal 없음)이 반경 R 안을 지나는 수. 사용: python t96p_occ.py [R]
import sys, json, numpy as np, t96p as K, t96p_b as B
R = float(sys.argv[1]) if len(sys.argv) > 1 else 50
c = dict(B.CFG, G=(-9999, -9999)); xs = np.arange(50, 1400, 50); ys = np.arange(770, 970, 25)
H = np.zeros((len(ys), len(xs)), int)
for key, it in (('old', False), ('item', True)):
    T = K.table(K.item_lay if it else K.old_lay, key); E = B.rows_of(T, it); m = T['res'] != 1; E = E[m]
    o = K.run_rows(lambda L, it2: B.lay(c, L, it2), E, trace=True, maxf=3000)
    for t in o['tr']:
        p = t[:, :2]; p = p[p[:, 1] > 700]
        if not len(p): continue
        d = np.hypot(p[:, 0][None, None, :] - xs[None, :, None], p[:, 1][None, None, :] - ys[:, None, None]).min(2)
        H += d < R
np.set_printoptions(linewidth=250); print('x', xs); [print(y, H[i]) for i, y in enumerate(ys)]
