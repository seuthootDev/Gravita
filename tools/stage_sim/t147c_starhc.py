# T147c 별 해법 국소 오르기: 별 먹는 좋은 승리 띠(다섯 조작 ±8) 최솟값을 올림. python t147c_starhc.py <lay.json> x,y c0(L,A,N1,G,N2) [iters]
import sys, json, numpy as np, t147c_g as S, t147c_opt as O
l = json.load(open(sys.argv[1])); l['star'] = tuple(map(float, sys.argv[2].split(','))); c = [int(x) for x in sys.argv[3].split(',')]
it = int(sys.argv[4]) if len(sys.argv) > 4 else 200; r = np.random.default_rng(0)
def sb(c):
    P = []
    for k in range(5):
        for d in O.D: v = list(c); v[k] += d; v[0] %= S.PER; P.append(v)
    q = O.run1(l, P); w0 = (q['res'] == 1) & (q['wind_f'] > 0) & (q['got'] > 0); w = []
    for k in range(5):
        wk = w0[k*17:(k+1)*17]
        if not wk[8]: w.append(0); continue
        a = b = 8
        while a > 0 and wk[a - 1]: a -= 1
        while b < 16 and wk[b + 1]: b += 1
        w.append(b - a + 1)
    return w
def key(w): return (min(w), sum(w))
best = sb(c); print('start', c, best, flush=True)
for i in range(it):
    c2 = list(c)
    for _ in range(int(r.integers(1, 3))): j = int(r.integers(0, 5)); c2[j] = max(1, c2[j] + int(r.integers(-3, 4)))
    w = sb(c2)
    if key(w) > key(best): c, best = c2, w; print(i, c, best, flush=True)
print('best', c, best)
