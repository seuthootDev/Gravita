# T67 배치 하나의 (L × N) 글자 지도. W = WIN, 그 밖은 실패 코드 첫 글자. 사용: python t67m.py '<lay json>' [Lstep] [Nstep] [geo_off]
import sys, json, numpy as np
from sim16 import run
CH = {0: '.', 1: 'W', 2: 'p', 4: 'o', 6: 'a', 9: 's'}
lay = json.loads(sys.argv[1]); Ls = int(sys.argv[2]) if len(sys.argv) > 2 else 6; Nst = int(sys.argv[3]) if len(sys.argv) > 3 else 3
kw = dict(geo_on=False) if len(sys.argv) > 4 else {}
NF = int(round(lay['fuel']*60)); Ns = np.arange(0, NF + 1, Nst)
print('N:', ' '.join(str(n) for n in Ns[::5]))
for L in range(0, 2*int(lay['geo'][0]['flip']*60), Ls):
    o = run(lay, np.full(len(Ns), L), L + Ns, L=L, maxf=1500, **kw)
    print(f'{L:4d} ' + ''.join(CH.get(int(r), '?') for r in o['res']), int((o['res'] == 1).sum()))
