# T132c 탐색: 궤적 찍기
import sys, numpy as np, sim33
def show(lay, A=0, B=0, L=0, A2=None, B2=None, step=30, maxf=1500):
    r = sim33.run(lay, [A], [B], L=L, A2=None if A2 is None else [A2], B2=None if B2 is None else [B2], maxf=maxf, trace=True)
    pts = [(round(float(t[0][0])), round(float(t[1][0])), round(float(np.hypot(t[2][0], t[3][0]))), round(float(t[4][0]), 2)) for t in r['tr'][::step]]
    print('res', r['res'][0], 'fr', r['fr'][0], 'spr', r['sprite_f'][0], 'heat', round(float(r['peak_heat'][0]), 2), 'cap', r['cap_n'][0], 'seal', r['seal_n'][0], 'used', round(float(r['used'][0]), 2))
    print(pts)
    return r
