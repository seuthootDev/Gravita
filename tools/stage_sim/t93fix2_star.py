# INBOX 93: 별 자리 후보마다 (n0,a,n1) 별+WIN 격자(L c n2 고정) → min(a 띠, n1 띠) 최대 · 기본 해법이 별을 먹지 않는지
import sys, json, time, numpy as np, t93fix2_win as Wn
src = open('t93fix2_grid.py', encoding='utf-8').read(); exec('def runs' + src.split('def runs')[1].split('R = ')[0])
Wn.setup(); t0 = time.time(); BASE = dict(L=258, n0=21, a=243, n1=25, c=0, n2=30)
N0 = np.arange(14, 31); A = np.arange(200, 292); N1 = np.arange(4, 60)
n0, a, n1 = (v.ravel() for v in np.meshgrid(N0, A, N1, indexing='ij'))
o0 = Wn.play(258, n0, a, n1, 0, 30); TOT = int(((o0['res'] == 1) & (o0['warped'] == 1)).sum()); print('total wins', TOT)
for st in json.loads(sys.argv[1]):
    if time.time()-t0 > 250: break
    b = Wn.play(**BASE, star=tuple(st))
    if b['got'][0]: print(st, 'base eats star'); continue
    o = Wn.play(258, n0, a, n1, 0, 30, star=tuple(st)); g = ((o['res'] == 1) & (o['warped'] == 1) & (o['got'] > 0)).reshape(len(N0), len(A), len(N1))
    if not g.any(): print(st, 0); continue
    R = [runs(g, ax) for ax in range(3)]; m = np.minimum(R[1], R[2]); f = m.argmax(); i, j, k = np.unravel_index(f, m.shape)
    print(st, 'cells', int(g.sum()), 'best', int(m.max()), dict(n0=int(N0[i]), a=int(A[j]), n1=int(N1[k])), 'n0 with>=6', [int(N0[x]) for x in range(len(N0)) if m[x].max() >= 6], round(time.time()-t0), flush=True)
