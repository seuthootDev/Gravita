# T79 Stage 45 구간 1(고정): 우주선 (110,600) →(200,0) → 위로 부는 띠가 들어 올림(−31°) → 은하수 길 입구 G0 → 길 → 출구 E.
#  seg1(E, ang) = 길 = G0 → G0+(90,−60) → E − u·110 → E (u = 출구 방향). 출발 프레임과 상관없이 길까지는 같은 길(정지 배치).
import numpy as np
from sim18 import run
SHIP = (110, 600); V0 = (200, 0); WB = (0, 0, 1400, 756)
BELT = dict(p=(320, 540), size=(280, 200), ang=-90)
G0 = (513, 482)


def rail(E, ang):
    u = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))]); E = np.array(E, float)
    return [G0, (G0[0] + 90, G0[1] - 60), tuple(float(round(v)) for v in E - u*110), tuple(float(v) for v in E)]


def seg1(E=(860, 200), ang=20.0, fuel=1.0):
    return dict(ship=SHIP, v0=V0, fuel=fuel, wb=WB, wind=[dict(BELT)], rail=[dict(pts=rail(E, ang))])


if __name__ == '__main__':
    lay = seg1()
    o = run(lay, np.zeros(61, int) + 0, np.arange(61), maxf=900)
    print('방치 board', o['board_f'][0], 'exit', o['exit_f'][0])
    ob = run(lay, [0], [0], maxf=200, trace=True); bf = int(ob['board_f'][0])
    o = run(lay, np.full(61, bf), bf + np.arange(61), maxf=900)
    print('길 위 N 밀기 exit', o['exit_f'][::10])
    o = run(lay, [0], [0], maxf=900, wind_on=False); print('띠 끔', o['res'], o['fr'], o['board_f'])
