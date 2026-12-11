# T115 해법 확인: python t115sol.py L N1 D2 N2 [item 키:번호:아이템]  (전체 배치 = t115f.full, env FIN 그대로)
import os, sys, json, numpy as np
import sim28 as S
import t115f as F
from t115x import chf
lay = F.full()
L, N1, D2, N2 = (int(v) for v in sys.argv[1:5])
for a in sys.argv[5:]:
    k, i, it = a.split(':'); lay[k][int(i)]['item'] = it
c = int(chf(lay, np.array([L]), np.array([N1]))[0]); a2 = c + 1 + D2 if c >= 0 else 10**6
o = S.run(lay, [L], [L + N1], L=L, A2=np.array([a2]), B2=np.array([a2 + N2]), maxf=L + 2400)
print(dict(res=int(o['res'][0]), fr=int(o['fr'][0]), age=int(o['fr'][0]) - L, used=round(float(o['used'][0]), 3), star=bool(o['got'][0]), charge=c, A2=a2, B2=a2 + N2,
           seal=int(o['seal_n'][0]), fin_f=int(o['fin_f'][0]), fin_age=int(o['fin_age'][0]), board=int(o['board_f'][0]), exit=int(o['exit_f'][0])))
print('solution_thrust', [L, L + N1, a2, a2 + N2] if N2 else [L, L + N1], 'launch', L)
