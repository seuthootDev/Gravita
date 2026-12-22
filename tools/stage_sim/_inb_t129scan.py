# INBOX 2026-12-22 11:00: Stage 129 본 맵 2 출발 L a:b, 넓은 무작위 밀기 n → _inb_t129_<a>.npz (승리 = res 1)
import sys, time, json, numpy as np, t147i_g as g
l = json.load(open('t147i_c.json'))['l']
if __name__ == '__main__':
    a, b = [int(x) for x in sys.argv[1].split(':')]; n = int(sys.argv[2]); out = []; t0 = time.time()
    if a == 0: print('SOL', g.go(l, [[x] for x in [490, 16, 25, 213, 8]])['res'], flush=True)
    for L in range(a, b):
        r = np.random.default_rng(2000 + L); X = [np.full(n, L), r.integers(0, 200, n), r.integers(0, 27, n), r.integers(0, 400, n), r.integers(0, 27, n)]
        q = g.go(l, X); res = np.asarray(q['res'])
        for i in np.where(res == 1)[0]: out.append([L] + [int(x[i]) for x in X[1:]] + [float(q['used'][i])])
    np.savez(f'_inb_t129_{a}.npz', W=np.array(out, float).reshape(-1, 6))
    print(a, b, 'wins', len(out), 'L', sorted(set(int(o[0]) for o in out))[:20], 'secs', round(time.time() - t0), flush=True)
