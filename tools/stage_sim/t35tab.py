# T35 표: A(출발 뒤 미는 시작) × N(길이) 글자 지도. 켬 | 얼음만 끔(i) | 화염만 끔(f). 사용: python t35tab.py "<lay, G>" A0 A1 [st]
import sys, numpy as np, sim12 as S, t33r as Q
CODE = {0: 'T', 1: 'W', 2: 'P', 4: 'O', 7: 'U', 8: 'H'}
lay = eval(sys.argv[1]); a0, a1 = int(sys.argv[2]), int(sys.argv[3]); st = int(sys.argv[4]) if len(sys.argv) > 4 else 2
F = int(round(lay['fuel']*60)); As = np.arange(a0, a1+1, st); lens = np.arange(0, F+1)
AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
R = [S.run(l, A, A+N, L=0, maxf=1800) for l in (lay, Q.strip(lay, 'ice'), Q.strip(lay, 'fire'))]
g = lambda o: o['res'].reshape(AA.shape)
o, oi, of = R; W = g(o) == 1; U = o['used'].reshape(AA.shape); Gt = o['got'].reshape(AA.shape)
print('win', int(W.sum()), 'low', int((W & (U < .7)).sum()), 'ice-off win', int((g(oi) == 1).sum()), 'ice-on-only', int((W & (g(oi) != 1)).sum()),
      'fire-off win', int((g(of) == 1).sum()), 'idle', CODE[int(S.run(lay, [0], [0], maxf=1800)['res'][0])], 'star', int((W & Gt).sum()))
for i, a in enumerate(As):
    print('A=%3d' % a, ''.join(('w' if Gt[i, j] else 'W') if c == 1 else CODE[int(c)] for j, c in enumerate(g(o)[i])), '|i', ''.join(CODE[int(c)] for c in g(oi)[i]), '|f', ''.join(CODE[int(c)] for c in g(of)[i]))
