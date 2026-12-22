import numpy as np, _inb_t120 as T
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
