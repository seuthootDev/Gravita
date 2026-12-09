# T79 Stage 45 엔진 해법 프레임: FRB burst_phase PH(초)로 실제 출발 L(위상 트릭 없음). 출력 = solution_thrust 절대 프레임 + 끔 결과.
#  사용: python t79sol.py L N1 N2 [item]    (env T79FUEL·STAR)
import sys, os, numpy as np, t79c
from sim18 import run
PH = 0.6
lay = dict(t79c.LAY, star=tuple(map(int, os.environ.get('STAR', '996,204').split(','))))
lay = dict(lay, planets=[dict(lay['planets'][0], phase=PH)] + lay['planets'][1:])


def go(L, n1, n2, item=None, witem=None, **kw):
    l2 = dict(lay, planets=[dict(lay['planets'][0], **({'item': item} if item else {}))] + lay['planets'][1:])
    if witem: l2['wind'] = [dict(lay['wind'][0], item=witem)]
    a = L + t79c.BF
    o1 = run(l2, [a], [a + n1], L=L, maxf=L + 1500)
    c = int(o1['charge_f'][0]); a2 = c + 1 if c >= 0 else 10**6
    o = run(l2, [a], [a + n1], L=L, A2=np.array([a2]), B2=np.array([a2 + n2]), maxf=L + 1500, **kw)
    return o, [a, a + n1] + ([a2, a2 + n2] if n2 else [])


if __name__ == '__main__':
    L, n1, n2 = map(int, sys.argv[1:4]); it = sys.argv[4] if len(sys.argv) > 4 else None
    o, thr = go(L, n1, n2, it); print('thrust', thr, 'launch', L, 'res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'used', round(float(o['used'][0]), 3),
                                       'star', bool(o['got'][0]), 'board', int(o['board_f'][0]), 'exit', int(o['exit_f'][0]), 'charge', int(o['charge_f'][0]), 'frb', int(o['frb_f'][0]))
    for nm, a, kw in (('돌풍 끔', dict(item='ability_off'), {}), ('띠 끔', dict(witem='ability_off'), {}), ('정거장 끔', {}, dict(charger_on=False)),
                      ('길 끔', {}, dict(rail_on=False))):
        pass
        o, _ = go(L, n1, n2, **a, **kw); print(' ', nm, int(o['res'][0]), int(o['fr'][0]))
