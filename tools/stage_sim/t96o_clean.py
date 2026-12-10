# _t96o_occ 지도에서 반경 rad 안이 깨끗한 칸 그림(# 깨끗, . 줄 지남). 사용: python t96o_clean.py W rad
import sys, numpy as np
W = int(sys.argv[1]); rad = int(sys.argv[2]); occ = np.load('_t96o_occ_%d.npz' % W)['occ'] > 0
k = rad // 10; yy, xx = np.mgrid[-k:k+1, -k:k+1]; disk = (yy**2 + xx**2) <= k*k
from scipy.ndimage import binary_dilation
bad = binary_dilation(occ, structure=disk)
np.save('_t96o_bad_%d_%d.npy' % (W, rad), bad)
print('     ' + ''.join('%-5d' % x for x in range(900, W, 100)))
for yi in range(8, 84, 2):
    y = yi*10 - 80
    print('%4d ' % y + ''.join('#' if not bad[yi, (x+80)//10] else '.' for x in range(900, W, 20)))
