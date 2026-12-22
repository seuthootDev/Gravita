# L 범위 a:b 마다 넓은 무작위 밀기 표본 n개 → 승리 입력 저장 _inb_t120_<a>.npz
import sys, time, numpy as np, _inb_t120 as T
a, b = [int(x) for x in sys.argv[1].split(':')]; n = int(sys.argv[2]); out = []; cnt = {}
t0 = time.time()
for L in range(a, b):
    r = np.random.default_rng(1000 + L); X = [r.integers(0, 300, n), r.integers(0, 61, n), r.integers(0, 400, n), r.integers(0, 61, n)]
    q = T.run(L, *X); res = np.asarray(q['res']); w = res == 1
    for k in range(len(res)): pass
    u, c = np.unique(res, return_counts=True); cnt[L] = dict(zip(u.tolist(), c.tolist()))
    for i in np.where(w)[0]: out.append((L, X[0][i], X[1][i], X[2][i], X[3][i], q['used'][i]))
np.savez(f'_inb_t120_{a}.npz', W=np.array(out, float).reshape(-1, 6), cnt=np.array([str(cnt)]))
print(a, b, 'wins', len(out), 'L with wins', len(set(int(o[0]) for o in out)), 'secs', round(time.time() - t0))
