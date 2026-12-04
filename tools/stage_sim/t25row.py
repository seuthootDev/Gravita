# T25 A=0에서 길이별 결과 코드·반사 횟수·별·프레임. 사용: python t25row.py "<lay>"
import sys, numpy as np, sim11 as S
lay = eval(sys.argv[1]); F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1)
o = S.run(lay, np.zeros(len(lens), int), lens, L=0, maxf=2400)
C = {0: 'T', 1: 'W', 2: 'P', 4: 'm', 7: 'X'}
print(''.join(('S' if o['got'][i] and o['res'][i] == 1 else C[int(o['res'][i])]) for i in range(len(lens))))
print('bounces', ''.join(str(min(9, int(b))) for b in o['bounces']))
for n in range(0, F+1, 6): print(n, C[int(o['res'][n])], int(o['fr'][n]), round(float(o['used'][n]), 2))
