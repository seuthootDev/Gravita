# T26 정거장 끔 + 두 구간(합 = 지급량) WIN 목록. 사용: python t26two.py "<lay>"
import sys, numpy as np, sim11 as S
lay = eval(sys.argv[1]); F = int(round(lay['fuel']*60)); A1 = []; B1 = []; A2 = []; B2 = []
for a in range(0, 241, 4):
    for n1 in range(0, F+1, 2):
        for a2 in range(a+n1+2, a+n1+500, 6):
            A1.append(a); B1.append(a+n1); A2.append(a2); B2.append(a2+F-n1)
o = S.run(lay, np.array(A1), np.array(B1), L=0, A2=np.array(A2), B2=np.array(B2), maxf=1500, charger_on=False)
w = np.nonzero(o['res'] == 1)[0]; print('wins', len(w), 'of', len(A1))
for i in w[:12]: print(A1[i], B1[i], A2[i], B2[i], o['fr'][i])
