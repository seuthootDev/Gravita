# T89 피날레(진짜 물리) 시뮬 대조: Stage 50 배치 + lay['fin'](sim19). 엔진 = 임시 하네스(_finale_age·_done_age_mark·finale_arrived).
#  사용: python t89.py [sol|grid]   출력: 이름 L 결과 진입 프레임(엔진 frame = L + fin_f) 도착 나이.
import sys, numpy as np
from sim19 import run
from t86g import with_L

LAY = dict(ship=(100, 357), v0=(260, 0), wb=(0, 0, 2100, 900), vmax=410.0, fuel=1.6, star=(504, 252),
           planets=[dict(p=(694, 406), cls=2, ab='giant', dir=-101.3, phase=3.0), dict(p=(376, 280), cls=0, ab='blue', dir=105.5),
                    dict(p=(1102, 420), cls=2, ab='tgf', phase=1.76)],
           wind=[dict(p=(1279, 532), size=(300, 160), ang=-162.6)],
           rail=[dict(pts=[(1168, 210), (1215, 245), (1280, 274), (1360, 260)])],
           fin=dict(p=(1200, 216), r=72.0, G=(1870, 290), vmax=900.0, maxf=600,
                    boosters=[dict(p=(1419, 166), cls=0, ab='blue', dir=24.9), dict(p=(1592, 315), cls=1, ab='blue', dir=-58.9),
                              dict(p=(1723, 284), cls=1, ab='blue', dir=-56.7), dict(p=(1853, 67), cls=1, ab='blue', dir=24.9)]))
NAME = {0: 'RUN', 1: 'ARRIVE', 2: 'PLANET', 4: 'MAP_OUT', 11: 'JET', 12: 'LOST', 13: 'TIMEOUT'}


def show(tag, L, o, i=0):
    print(tag, L, NAME.get(int(o['res'][i]), o['res'][i]), 'entry', L + int(o['fin_f'][i]) if o['fin_f'][i] >= 0 else -1,
          'age', int(o['fin_age'][i]), 'star', bool(o['got'][i]))


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'sol'
    if mode == 'sol':
        show('base', 150, run(with_L(LAY, 150), [0], [80], maxf=1400))
        show('star', 150, run(with_L(LAY, 150), [0], [0], A2=np.array([95]), B2=np.array([191]), maxf=1400))
        show('star102', 150, run(with_L(LAY, 150), [0], [0], A2=np.array([102]), B2=np.array([198]), maxf=1400))
        it = dict(LAY, planets=[dict(p, item='ability_off') if p['ab'] == 'giant' else p for p in LAY['planets']])
        show('item', 20, run(with_L(it, 20), [0], [80], maxf=1400))
        show('idle', 150, run(with_L(LAY, 150), [0], [0], maxf=1400))
    else:
        for L in range(60, 204, 24):
            Ns = list(range(40, 97, 14))
            o = run(with_L(LAY, L), np.zeros(len(Ns), int), np.array(Ns), maxf=1400)
            for i, N in enumerate(Ns): show('grid N%d' % N, L, o, i)
