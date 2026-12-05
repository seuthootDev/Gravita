# T28 정거장 끔 + 두 구간(합 = 지급량) WIN 검사, 5분 제한용으로 추진 시작 A를 나눠 돈다(t26two와 같은 계획).
# 사용: python t28two.py "<lay>" <a0> <a1>   (a0 ≤ A < a1, 4 간격). WIN 줄은 바로 출력.
import sys, time, numpy as np, sim11 as S
lay = eval(sys.argv[1]); a0, a1 = int(sys.argv[2]), int(sys.argv[3]); F = int(round(lay['fuel']*60)); t0 = time.time(); tot = 0; wins = 0
for a in range(a0, a1, 4):
    A1 = []; B1 = []; A2 = []; B2 = []
    for n1 in range(0, F+1, 2):
        for a2 in range(a+n1+2, a+n1+500, 6):
            A1.append(a); B1.append(a+n1); A2.append(a2); B2.append(a2+F-n1)
    o = S.run(lay, np.array(A1), np.array(B1), L=0, A2=np.array(A2), B2=np.array(B2), maxf=1500, charger_on=False)
    w = np.nonzero(o['res'] == 1)[0]; tot += len(A1); wins += len(w)
    for i in w[:3]: print('WIN', A1[i], B1[i], A2[i], B2[i], o['fr'][i], flush=True)
print('wins', wins, 'of', tot, 'time', round(time.time()-t0, 1), flush=True)
