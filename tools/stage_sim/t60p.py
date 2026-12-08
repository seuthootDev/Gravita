# T60 궤적 하나 요약: 30프레임마다 위치·속도·연료·열. python t60p.py "<lay>" B1 A2 [B2]
import sys, numpy as np, sim14 as S
lay = eval(sys.argv[1]); B1 = int(sys.argv[2]); A2 = int(sys.argv[3]); B2 = int(sys.argv[4]) if len(sys.argv) > 4 else 99999
o = S.run(lay, [0], [B1], A2=np.array([A2]), B2=np.array([B2]), maxf=1500, trace=True)
print('res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'used', round(float(o['used'][0]), 2), 'sprite_f', int(o['sprite_f'][0]), 'peak_heat', round(float(o['peak_heat'][0]), 2))
for t in range(0, len(o['tr']), 30):
    x, y, vx, vy, f = (float(v[0]) for v in o['tr'][t])
    print(t, round(x), round(y), 'v', round(np.hypot(vx, vy)), 'fuel', round(f, 2))
