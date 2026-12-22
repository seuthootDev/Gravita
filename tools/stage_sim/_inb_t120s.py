import sys, time, numpy as np, _inb_t120 as T
r = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 0); n = int(sys.argv[2])
Ls = [int(x) for x in sys.argv[1].split(',')] if ',' in sys.argv[1] else range(*[int(x) for x in sys.argv[1].split(':')])
for L in Ls:
    t = time.time(); X = [r.integers(0, 300, n), r.integers(0, 61, n), r.integers(0, 400, n), r.integers(0, 61, n)]
    q = T.run(L, *X); u, c = np.unique(q['res'], return_counts=True); w = np.where(q['res'] == 1)[0]
    print(L, round(time.time() - t, 1), dict(zip(u.tolist(), c.tolist())), [tuple(int(x[i]) for x in X) for i in w[:3]], flush=True)
