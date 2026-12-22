import sys, numpy as np, _inb_t120 as T
W = np.concatenate([np.load(f'_inb_t120_{a}.npz')['W'] for a in (0, 30, 200)])
Ls = sorted(set(W[:, 0].astype(int).tolist())); print('wins', len(W), 'L with wins', len(Ls), 'earliest', Ls[:5])
# 연속 창
seg = []; s = Ls[0]; p = s
for x in Ls[1:]:
    if x != p + 1: seg.append((s, p)); s = x
    p = x
seg.append((s, p)); print('L windows', seg)
LMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 300
C = W[(W[:, 0] <= LMAX) & (W[:, 5] >= .70) & (W[:, 5] <= .90) & (W[:, 2] >= 3) & (W[:, 4] >= 3)]
print('cands', len(C))
D = np.arange(-9, 10)
def band(v):
    out = []
    for k in range(5):
        best = 0
        for absolute in ((False, True) if k in (1, 2) else (False,)):
            P = np.tile(v, (19, 1)).astype(int); P[:, k] += D
            if absolute: P[:, 3] -= D
            if (P < 0).any(): ok = np.zeros(19, bool)
            ok = np.zeros(19, bool); m = (P >= 0).all(1)
            for L in sorted(set(P[m, 0].tolist())):
                i = np.where(m & (P[:, 0] == L))[0]; q = T.run(L, P[i, 1], P[i, 2], P[i, 3], P[i, 4]); ok[i] = np.asarray(q['res']) == 1
            a = b = 9
            while ok[9] and a > 0 and ok[a - 1]: a -= 1
            while ok[9] and b < 18 and ok[b + 1]: b += 1
            best = max(best, (b - a + 1) if ok[9] else 0)
        out.append(best)
    return out
r = np.random.default_rng(0); idx = r.choice(len(C), min(len(C), int(sys.argv[2]) if len(sys.argv) > 2 else 300), replace=False)
res = []
for i in idx:
    v = C[i, :5].astype(int); b = band(v); res.append((min(b), sum(b), v.tolist(), b, round(float(C[i, 5]), 3)))
res.sort(reverse=True)
for x in res[:15]: print(x)
