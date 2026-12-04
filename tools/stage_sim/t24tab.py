# T24 최종 배치 표: 출발 L × 추진 길이(출발 직후부터). S=별 먹고 WIN, W=별 없이 WIN, 그 외 실패 코드 소문자.
import sys, numpy as np, sim11 as S
CODE = {0: 't', 1: 'W', 2: 'p', 4: '.', 5: 'b', 6: 'h', 7: 'x'}
lay = eval(sys.argv[1]); L0, L1, Ls_ = eval(sys.argv[2])
F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1)
print('     ' + ''.join(str((n//10) % 10) if n % 10 == 0 else ' ' for n in lens))
for L in range(L0, L1, Ls_):
    o = S.run(lay, np.full(len(lens), L), L+lens, L=L, maxf=L+1200)
    print('%4d ' % L + ''.join(('S' if g else 'W') if r == 1 else CODE[int(r)] for r, g in zip(o['res'], o['got'])))
