# A1 여러 값 큐브 → 조작 폭 (adapt: A1 ±8)
import sys, os, time, numpy as np, sim33
from _t91q import lay, cube, L
G = tuple(map(float, os.environ['G'].split(','))) if 'G' in os.environ else None
ST = tuple(map(float, os.environ['ST'].split(','))) if 'ST' in os.environ else None
kw = {}
if G: kw['G'] = G
if ST: kw['star'] = ST
l = lay(**kw)
D0 = np.arange(0, 61); N0s = np.arange(1, 17); N1s = np.arange(0, 60)
A1s = np.arange(int(os.environ.get('A1LO', 440)), int(os.environ.get('A1HI', 495)))
t = time.time()
Ws = []; Ss = []; Us = []
for a in A1s:
    r, sh = cube(l, D0, N0s, N1s, A1=int(a))
    w = (r['res'] == 1).reshape(sh); Ws.append(w); Ss.append(w & r['got'].reshape(sh)); Us.append(r['used'].reshape(sh))
Ws = np.array(Ws); Ss = np.array(Ss); Us = np.array(Us)
np.savez('_t91all.npz', W=Ws, S=Ss, U=Us, A1s=A1s)
print('time', round(time.time() - t, 1))
