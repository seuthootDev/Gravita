# T26 추진 시작 A마다 길이별 결과(W WIN, P 행성, m 맵 밖, S 별 WIN, . 기타)와 연료 사용 범위. 사용: python t26row.py "<lay>" "[A,...]"
import sys, numpy as np, sim11 as S
lay = eval(sys.argv[1]); F = int(round(lay['fuel']*60)); lens = np.arange(0, int(F*1.3)+80)
C = {0: 'T', 1: 'W', 2: 'P', 4: 'm', 7: 'X'}
for A in eval(sys.argv[2]):
    o = S.run(lay, np.full(len(lens), A), A+lens, L=0, maxf=2400)
    print('A%3d' % A, ''.join(('S' if o['got'][i] and o['res'][i] == 1 else C[int(o['res'][i])]) for i in range(len(lens))))
    w = o['res'] == 1
    if w.any():
        print('     lens', int(lens[w].min()), int(lens[w].max()), 'used', round(float(o['used'][w].min()), 2), round(float(o['used'][w].max()), 2),
              'charge_f', sorted(set(int(c) for c in o['charge_f'][w]))[:3], 'fr', int(o['fr'][w].min()), int(o['fr'][w].max()))
