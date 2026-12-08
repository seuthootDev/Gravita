# T69 Stage 39 탐색 1: 은하수 길 끝 → 블랙홀 근점 → 출구 행성 → Goal 칸. 정지 배치, L = 0.
#  mk(bh, E, ang, P, cls) = 배치. 길 = 입구(220,540) → (300,540) → E − u·110 → E (u = 내림 방향).
#  peri(lay) = 방치 궤적의 블랙홀 최근접 (프레임, 거리, 속력).
import sys, numpy as np, time
from sim16 import run
SHIP = (130, 540); GATE = (220, 540)


def rail(E, ang):
    u = np.array([np.cos(ang), np.sin(ang)]); E = np.array(E, float)
    return dict(pts=[GATE, (300, 540), tuple(float(round(v)) for v in E - u*110), tuple(E)])


def mk(bh, E, ang, P=None, cls=1, G=None, star=None, fuel=0.5):
    lay = dict(ship=SHIP, v0=(200, 0), fuel=fuel, wb=(0, 0, 1152, 648), rail=[rail(E, ang)], bh=[bh], vmax=1100.0,
               planets=[] if P is None else [dict(p=P, cls=cls)])
    if G is not None: lay['G'] = G
    if star is not None: lay['star'] = star
    return lay


def peri(lay, A=0, N=0, maxf=700):
    o = run(lay, [A], [A+N], L=0, maxf=maxf, trace=True)
    bh = lay['bh'][0]
    d = [float(np.hypot(t[0][0]-bh[0], t[1][0]-bh[1])) for t in o['tr']]
    k = int(np.argmin(d)); t = o['tr'][k]
    return k, d[k], float(np.hypot(t[2][0], t[3][0])), int(o['res'][0]), int(o['fr'][0]), int(o['exit_f'][0])


if __name__ == '__main__':
    bh = (float(sys.argv[1]), float(sys.argv[2])); E = (float(sys.argv[3]), float(sys.argv[4])); ang = np.radians(float(sys.argv[5]))
    lay = mk(bh, E, ang)
    print(peri(lay))
