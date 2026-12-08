# T66 Stage 36 저장 해법 시뮬 결과(sim16, 씬 반올림 값). 엔진 프레임: WIN = fr, 소행성·행성 = fr + 1, MAP_OUT = fr − 1.
import numpy as np, sim16 as S
from t66c import LAY
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 6: 'HAZARD'}
def eng(c, f): return 7200 if c == 0 else (f if c == 1 else (f - 1 if c == 4 else f + 1))
if __name__ == '__main__':
  for name, L, A, B, kw in (('base', 120, 120, 220, {}), ('star', 88, 88, 118, {}), ('idle', 120, 120, 120, {}),
                          ('rail_off', 120, 120, 220, dict(rail_on=False)), ('no_ast', 0, 0, 100, {})):
    lay = dict(LAY, ast=[]) if name == 'no_ast' else LAY
    o = S.run(lay, [A], [B], L=L, maxf=3000, **kw); c = int(o['res'][0]); f = int(o['fr'][0])
    print(name, CODE[c], 'sim_fr', f, 'engine', eng(c, f), 'fuel_left', round(2.0*(1-float(o['used'][0])), 3), 'used', round(float(o['used'][0]), 3),
          'star', bool(o['got'][0]), 'board', int(o['board_f'][0]), 'exit', int(o['exit_f'][0]))
