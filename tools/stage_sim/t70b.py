# T70 탐색 2: 폭풍 → 길 입구 G0. L마다 탑승 여부, 레일 끝 내림 프레임.
import sys, os, numpy as np
from sim16 import run
from t70a import SHIP, GEO
G0 = (426, 375)


def rail(E, ang):
    u = np.array([np.cos(ang), np.sin(ang)]); E = np.array(E, float)
    if os.environ.get('T70RAIL') == '2':  # T70 최종: 부드러운 꼭대기(끝 접선 = u 유지)
        return dict(pts=[G0, (520, 300), (590, 180), (640, 130), (676, 133), tuple(float(v) for v in E)])
    return dict(pts=[G0, (510, 320), (640, 250), tuple(float(round(v)) for v in E - u*110), tuple(float(v) for v in E)])


def mk(E=(820, 200), ang=0.3, planets=(), refl=(), G=None, star=None, fuel=1.0):
    lay = dict(ship=SHIP, v0=(0, -200), fuel=fuel, wb=(0, 0, 1400, 756), geo=[GEO], rail=[rail(E, ang)],
               planets=[dict(p=p, cls=c) for p, c in planets], refl=[dict(p=p, ang=a, len=l) for p, a, l in refl])
    if G is not None: lay['G'] = G
    if star is not None: lay['star'] = star
    return lay


if __name__ == '__main__':
    lay = mk()
    Ls = np.arange(0, 360)
    b = []
    for L in Ls:
        o = run(lay, [L], [L], L=L, maxf=L+500)
        b.append((int(o['board_f'][0]), int(o['exit_f'][0])))
    ok = [L for L, (bf, ef) in zip(Ls, b) if bf >= 0]
    print('board L', ok[0] if ok else None, ok[-1] if ok else None, len(ok))
    for L in (150, 200, 250, 285):
        print(L, b[L])
