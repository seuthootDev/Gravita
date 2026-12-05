# T32 후보 표: A(출발 뒤 미는 시작) × N(길이) 결과 글자 지도 + A마다 WIN 길이, 화염 켬/끔/중력 끔. 사용: python t32tab.py "<lay, G 포함>" [A간격] [Amax]
import sys, numpy as np, t31g as T
CODE = {0: 'T', 1: 'W', 2: 'P', 4: 'O', 8: 'H'}
if __name__ == '__main__':
    lay = eval(sys.argv[1]); st = int(sys.argv[2]) if len(sys.argv) > 2 else 4; am = int(sys.argv[3]) if len(sys.argv) > 3 else 240
    for kw in [{}, {'ability_on': False}, {'grav': False}]:
        As, lens, o = T.table(lay, st, Amax=am, **kw); W = o['res'] == 1
        print(kw, 'wins', int(W.sum()), 'low<70%', int((W & (o['used'] < 0.7)).sum()))
        if kw.get('grav') is False: continue
        for i, a in enumerate(As):
            ph = round(float(o['peak_heat'][i][W[i]].max()), 2) if W[i].any() else ''
            print('A=%3d' % a, ''.join(CODE[int(c)] for c in o['res'][i]), T.runs(lens, W[i]), ph)
