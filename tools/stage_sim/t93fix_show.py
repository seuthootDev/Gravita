# INBOX 93: 배치 JSON에서 L=0 (n0,a)별 이기는 n1 띠(상한 있는 것) · 대표 해법 길 점 · 방치/한 번 밀기
import os, sys, json, numpy as np, sim33, t132c_lay as T, t132c_loc as Lc, t93fix_loc as Q, t93fix_full as F
s = json.loads(sys.argv[1]); Q.setl(s); L = int(sys.argv[2]) if len(sys.argv) > 2 else 0
kw = dict(G=T.G, pm=T.PM)
n6, mx, best = F.ev(T.E, Ls=[L], lay_kw=kw)
P = np.array([(n0, a, n1) for n0 in (18, 22, 26) for a in range(200, 300, 3) for n1 in range(4, 45)])
cells = sorted(((v, k) for (l_, k), v in best.items()), reverse=True)[:12]
G = np.array([(n0, a) for n0 in (18, 22, 26) for a in range(200, 300, 3)])
print('L', L, 'run>=6', n6, 'max', mx, 'top cells (run, n0, a):', [(v, *G[k].tolist()) for v, k in cells])
l = T.lay(fuel=Lc.F, **kw)
r = sim33.run(l, np.arange(0, 400, 2), np.arange(0, 400, 2), maxf=2000); print('idle wins', int((r['res'] == 1).sum()), 'idle res', np.unique(r['res'], return_counts=True))
w1 = 0
for L1 in range(0, 400, 10):
    N = np.arange(1, 60); r = sim33.run(l, L1+0*N, L1+N, L=L1, maxf=L1+1800); w1 += int((r['res'] == 1).sum())
print('single burn wins', w1)
