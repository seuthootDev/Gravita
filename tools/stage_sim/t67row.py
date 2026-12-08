# T67 (L × N) 1프레임 길이 지도 + 별. S = 별 WIN, W = WIN, 실패 = 코드 글자. 사용: python t67row.py '<lay json>' L0 L1 Lstep
import sys, json, numpy as np
from sim16 import run
CH = {0: '.', 1: 'W', 2: 'p', 4: 'o', 6: 'a', 9: 's'}
lay = json.loads(sys.argv[1]); L0, L1, LS = map(int, sys.argv[2:5])
NF = int(round(lay['fuel']*60)); Ns = np.arange(0, NF + 1)
print('     ' + ''.join(str(n//10) if n % 10 == 0 else ' ' for n in Ns))
for L in range(L0, L1, LS):
    o = run(lay, np.full(len(Ns), L), L + Ns, L=L, maxf=1500)
    s = ''.join('S' if (r == 1 and g) else CH.get(int(r), '?') for r, g in zip(o['res'], o['got']))
    print(f'{L:4d} {s} W{int((o["res"]==1).sum())} S{int(((o["res"]==1)&o["got"]).sum())}')
