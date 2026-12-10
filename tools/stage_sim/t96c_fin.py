# T96c 피날레 기믹 = 평소 기믹: 테스트 씬 scenes/tests/objects/T96c_FinaleRide.tscn의 시뮬 결과(sim22). ReplayRunner OBJ fin_ride_* 줄과
# 결과·프레임·arrived·finage(= fin_age)가 같아야 한다. 프레임 규약은 t91.py(피날레 = 진입 프레임, SGR = fr − 1).
# 배치: 우주선 (160,470)·(260,0) 출발 30, FinaleZone (400,470) r60 ride, finale_path = Small 얼음 (520,560) + Small 마그네타 (640,422)
#   spin 1 sgr_phase 3.5(피날레 중 링이 우주선을 지나감), Goal (800,640). frost_fin = 피날레 중 서리 프레임, ring_fin = 링에 닿은 피날레 프레임.
import numpy as np
from sim22 import run, PLANET, FROST_MARGIN, SGR_PERIOD, SGR_STEP, SGR_HALF_W
CODE = {1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 12: 'LOST', 13: 'FTIME', 14: 'SGR'}
ICE = dict(p=(520, 560), cls=0, ab='ice')
MG = dict(p=(640, 422), cls=0, ab='magnetar', spin=1, phase=3.5)
BASE = dict(ship=(160, 470), v0=(260, 0), fuel=1.0, planets=[ICE, MG], fin=dict(p=(400, 470), r=60.0, G=(800, 640), vmax=900.0, maxf=600))
CASES = [
    ('fin_ride_frost', BASE),
    ('fin_ride_frost_off', dict(BASE, planets=[dict(ICE, item='ability_off'), MG])),
    ('fin_ride_removed', dict(BASE, fin=None, G=(800, 640))),
]


def fin_counts(o, lay):
    fe = int(o['fin_f'][0]) - 1; age = int(o['fin_age'][0]); fr_ice = ring = 0
    if fe < 0: return 0, 0
    sh = int(round(MG['phase']*60)); mb, mgr = PLANET[0][0], PLANET[0][1]
    for f, (x, y, *_r) in enumerate(o['tr']):
        if f <= fe or f > fe + age: continue
        if np.hypot(x[0]-ICE['p'][0], y[0]-ICE['p'][1]) < PLANET[0][0] + FROST_MARGIN: fr_ice += 1
        R = mb + ((f + sh) % SGR_PERIOD)*SGR_STEP
        if R < mgr and abs(np.hypot(x[0]-MG['p'][0], y[0]-MG['p'][1]) - R) <= SGR_HALF_W: ring += 1
    return fr_ice, ring


if __name__ == '__main__':
    for name, lay in CASES:
        lay = {k: v for k, v in lay.items() if v is not None}
        o = run(lay, [0], [0], L=30, maxf=7300, trace=True)
        c = int(o['res'][0]); f = int(o['fr'][0])
        eng = f if c in (1, 12, 13) else (f - 1 if c in (4, 14) else f + 1)
        fi, rg = fin_counts(o, lay)
        print(name, CODE[c], 'engine', eng, 'arrived', c == 1 and 'fin' in lay, 'finage', int(o['fin_age'][0]), 'frost_fin', fi, 'ring_fin', rg)
