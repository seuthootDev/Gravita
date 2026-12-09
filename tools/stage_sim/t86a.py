# T86 구간 1 확인: Stage 49 핵심 + TGF(출발 직선 아래/위) → 49 Goal(844,330)에서 L × N 표 요약. 사용: python t86a.py x y cls phase [fuel]
import sys, numpy as np
from sim19 import run
from t86g import with_L
x, y, cls, ph = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]); fuel = float(sys.argv[5]) if len(sys.argv) > 5 else 0.8
lay = dict(ship=(100, 357), v0=(260, 0), fuel=fuel, G=(844, 330), wb=(0, 0, 1152, 648),
           planets=[dict(p=(694, 406), cls=2, ab='giant', dir=-101.3, phase=3.0), dict(p=(376, 280), cls=0, ab='blue', dir=105.5), dict(p=(x, y), cls=cls, ab='tgf', phase=ph)])
NF = int(round(fuel*60)); Ns = np.arange(0, NF + 1)
for nm, l0 in (('켬', lay), ('TGF 능력 끔', dict(lay, planets=lay['planets'][:2] + [dict(lay['planets'][2], item='ability_off')]))):
    good = []; tot = 0
    for L in range(0, 240, 2):
        o = run(with_L(l0, L), np.zeros(len(Ns), int), Ns, L=0, maxf=900)
        w = o['res'] == 1; tot += w.sum()
        r = m = 0
        for v in w: r = r + 1 if v else 0; m = max(m, r)
        good.append(m >= 15 or w[-1])
        if nm == '켬' and L % 16 == 0: print(L, ''.join('W' if v else ('L' if o['lock_f'][j] else '.') for j, v in enumerate(w)))
    s = ''.join('#' if g else '.' for g in good)
    print(nm, 'WIN', tot, s)
