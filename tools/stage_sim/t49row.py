# T49: 1프레임 격자 (구간 1 시작 A, 끝까지 꾹) × (둘째 추진 시작 = 충전 + d, 끝까지 꾹) WIN 지도. 글자: # WIN, . 정거장은 먹음, x 정거장 못 먹음.
#  사용: python t49row.py "<lay with G>" A0 A1 [dmax]
import sys, numpy as np, sim12 as S
lay = eval(sys.argv[1]); a0, a1 = int(sys.argv[2]), int(sys.argv[3]); dmax = int(sys.argv[4]) if len(sys.argv) > 4 else 80
F = int(round(lay['fuel']*60)); As = np.arange(a0, a1)
o = S.run(dict(lay, G=None), As, As+F, maxf=900); cf = o['charge_f']
ds = np.arange(0, dmax)
AA, DD = np.meshgrid(As, ds, indexing='ij'); CF = np.repeat(cf, len(ds))
A = AA.ravel(); D = DD.ravel(); A2 = np.where(CF >= 0, CF + D, 99999)
w = S.run(lay, A, A+F, A2=A2, B2=A2+F, maxf=1800)
Wm = (w['res'] == 1).reshape(len(As), len(ds))
for i, a in enumerate(As):
    print('A %3d cf %4d %s  %d' % (a, cf[i], ''.join('#' if x else ('.' if cf[i] >= 0 else 'x') for x in Wm[i]), Wm[i].sum()))
