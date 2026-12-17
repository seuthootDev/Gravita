# T137e: robust 좌표(시작 s = L+A, 끝 e = s+N)로 띠 재기. python t137e_se.py <npz> star|base
import sys, numpy as np
d = np.load(sys.argv[1]); LS, AS, NS = d['LS'], d['AS'], d['NS']; W = d['R'] == 1; GOT = d['GOT']
FRMAX = int(sys.argv[3]) if len(sys.argv) > 3 else 9999; W = W & (d['FR'] <= FRMAX)
W = W & GOT if sys.argv[2] == 'star' else W & ~GOT
S = set(); 
for i, a, n in np.argwhere(W): S.add((int(LS[i]), int(LS[i] + AS[a]), int(LS[i] + AS[a] + NS[n])))
def run(c, k):  # k=1: 시작만(끝 고정), k=2: 끝만
    lo = 0
    while True:
        q = list(c); q[k] -= lo + 1
        if k == 1: q[2] -= lo + 1
        if tuple(q) not in S: break
        lo += 1
    hi = 0
    while True:
        q = list(c); q[k] += hi + 1
        if k == 1: q[2] += hi + 1
        if tuple(q) not in S: break
        hi += 1
    return lo, hi
def runL(c):  # L만(시작·끝 같이 = A·N 고정)
    lo = 0
    while (c[0] - lo - 1, c[1] - lo - 1, c[2] - lo - 1) in S: lo += 1
    hi = 0
    while (c[0] + hi + 1, c[1] + hi + 1, c[2] + hi + 1) in S: hi += 1
    return lo, hi
out = []
for c in S:
    a = run(c, 1); n = run(c, 2); l_ = runL(c); out.append((min(min(a), min(n), min(l_), 4 if True else 0) + 0.01*(sum(a) + sum(n)), min(a), min(n), min(l_), c, a, n, l_))
out.sort(key=lambda o: -o[0])
for o in out[:8]: print('L s e', o[4], 'A0', o[5], 'N0', o[6], 'L', o[7], 'thrust', [o[4][1], o[4][2]], 'A N', o[4][1] - o[4][0], o[4][2] - o[4][1])
