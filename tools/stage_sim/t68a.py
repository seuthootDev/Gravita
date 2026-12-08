# T68 Stage 38 탐색 1: 레일 → 지자기 폭풍. 길이 N별 레일 내림·폭풍 통과·폭풍 뒤 방향.
import sys, numpy as np
from sim16 import run
RAIL = dict(pts=[(230,370),(310,230),(440,140),(580,150),(720,200),(820,230)])
GEO = dict(p=(1080,308), r=90.0, flip=3.0, phase=350/60)
LAY = dict(ship=(120,370), v0=(200,0), fuel=1.5, wb=(0,0,1728,756), rail=[RAIL],
           planets=[dict(p=(440,370), cls=1)], refl=[dict(p=(1250,540), ang=0.0, len=220)], geo=[GEO])
if __name__ == '__main__':
    for ph in (0.0, 3.0):
        lay = dict(LAY, geo=[dict(GEO, phase=ph)])
        NS = np.arange(0, 91, 10)
        o = run(lay, np.zeros(len(NS), int), NS, L=0, maxf=900, trace=True)
        tr = o['tr']
        for i, N in enumerate(NS):
            out = None
            prev_in = False
            for f, (x, y, vx, vy, fu) in enumerate(tr):
                d = np.hypot(x[i]-GEO['p'][0], y[i]-GEO['p'][1]); inn = d < GEO['r']
                if prev_in and not inn: out = (f, x[i], y[i], np.degrees(np.arctan2(vy[i], vx[i])), np.hypot(vx[i], vy[i])); break
                prev_in = inn
            print(ph, N, 'res', o['res'][i], o['fr'][i], 'board', o['board_f'][i], 'exit', o['exit_f'][i], 'geo_f', o['geo_f'][i], 'out', None if out is None else tuple(round(float(v),1) for v in out))
