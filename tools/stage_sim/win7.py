# Stage 7 창 확인: python win7.py '<layout json with G>' [off]
# 행 = 출발 L, 열 = 추진 길이. W=WIN(★=별도 먹음), P/M/O = 행성/달/맵밖, . = 시간초과
import sys, json, numpy as np
from sim7 import run
lay = json.loads(sys.argv[1]); off = int(sys.argv[2]) if len(sys.argv) > 2 else 0
fuelf = int(round(lay['fuel']*60))
Ls = list(range(*lay.get('Lr', [0, 600, 6]))); lens = list(range(*lay.get('lenr', [0, fuelf+1, 6])))
g = [(L, n) for L in Ls for n in lens]
Lv = np.array([a for a, _ in g]); A = Lv+off; B = A+np.array([n for _, n in g])
for moon in (True, False):
    res, fr, fuel, got, _ = run(lay, Lv, A, B, moon=moon, maxf=2400)
    print('moon' if moon else 'NO MOON', 'lens', lens[0], '..', lens[-1], 'step', lens[1]-lens[0])
    k = 0
    for L in Ls:
        row = ''
        for n in lens:
            r = res[k]; row += ('★' if got[k] else 'W') if r == 1 else '.PMO'[0 if r == 0 else r-1] if r != 1 else ''
            k += 1
        if moon or 'W' in row or '★' in row: print(f'{L:4d} {row}')
res, fr, fuel, got, _ = run(lay, np.array([0]), np.array([0]), np.array([0]), grav=False)
