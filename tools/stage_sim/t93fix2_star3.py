# INBOX 93: 별 (980,460) — (n0,a,n1) 별+WIN 격자(c -14, n2 30) → min(a,n1) 상위 칸의 띠 6개
import numpy as np, time, t93fix2_win as Wn
src = open('t93fix2_grid.py', encoding='utf-8').read(); exec('def runs' + src.split('def runs')[1].split('R = ')[0])
Wn.setup(); s = (980, 460); t0 = time.time()
N0 = np.arange(14, 31); A = np.arange(200, 292); N1 = np.arange(4, 60)
n0, a, n1 = (v.ravel() for v in np.meshgrid(N0, A, N1, indexing='ij'))
o = Wn.play(258, n0, a, n1, -14, 30, star=s); g = ((o['res'] == 1) & (o['warped'] == 1) & (o['got'] > 0)).reshape(len(N0), len(A), len(N1))
R = [runs(g, ax) for ax in range(3)]; m = np.minimum(R[1], R[2]); print('cells', g.sum(), 'best', m.max())
seen = 0
for f in np.argsort(-m.ravel())[:40]:
    i, j, k = np.unravel_index(f, m.shape); b = dict(L=258, n0=int(N0[i]), a=int(A[j]), n1=int(N1[k]), c=-14, n2=30)
    bd = {v: Wn.band(b, v, star=s)[0] for v in ('L', 'a', 'n1', 'c', 'n2')}
    print(min(bd.values()), b, bd, flush=True); seen += 1
    if time.time()-t0 > 200: break
