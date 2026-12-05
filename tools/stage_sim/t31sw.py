# T31 별 창: A=L 출발 직후 첫 구간 n1, 두 번째 구간 a2부터 남은 연료 끝까지. 별마다 (n1 → WIN·별 a2 범위) 출력.
# 사용: python t31sw.py "<lay, G·star 포함>"
import sys, numpy as np, sim12 as S
lay = eval(sys.argv[1]); F = int(round(lay['fuel']*60))
n1s = np.arange(40, F); a2s = np.arange(100, 420)
NN, AA = np.meshgrid(n1s, a2s, indexing='ij'); n1 = NN.ravel(); a2 = AA.ravel()
ok = a2 > n1 + 1
o = S.run(lay, np.zeros(ok.sum(), int), n1[ok], L=0, A2=a2[ok], B2=a2[ok]+F, maxf=1200)
W = np.zeros(n1.size, bool); G = np.zeros(n1.size, bool)
W[ok] = o['res'] == 1; G[ok] = W[ok] & o['got']
W = W.reshape(NN.shape); G = G.reshape(NN.shape)
print('wins', int(W.sum()), 'star wins', int(G.sum()))
for i, n in enumerate(n1s):
    s = a2s[G[i]]; w = a2s[W[i] & ~G[i]]
    if len(s) or i % 6 == 0: print('n1=%d star a2 %s  base-only a2 count %d' % (n, (int(s.min()), int(s.max()), len(s)) if len(s) else '-', len(w)))
