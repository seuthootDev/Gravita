import sys, numpy as np
z = np.load('_t91all.npz'); W, S, U, A1s = z['W'], z['S'], z['U'], z['A1s']
D0 = np.arange(0, 61); N0s = np.arange(1, 17); N1s = np.arange(0, 60)
FUEL = 72
def run(f, cap=10):
    n = 1
    for sg in (1, -1):
        for s in range(1, cap+1):
            if f(sg*s): n += 1
            else: break
    return n
def widths(M, ai, i, j, k):
    na = len(A1s)
    def ad(ii, jj, kk):  # adapt A1 ±8
        if not (0 <= ii < M.shape[1] and 0 <= jj < M.shape[2] and 0 <= kk < M.shape[3]): return False
        return M[max(0, ai-8):ai+9, ii, jj, kk].any()
    def fx(kk):
        if kk < 0: return False
        n0 = N0s[j]
        if n0 + N1s[min(kk, M.shape[3]-1)] >= FUEL or kk >= M.shape[3]:
            kk2 = min(FUEL - n0, M.shape[3]-1)
            return kk2 >= 0 and M[ai, i, j, kk2] and kk2 <= kk
        return M[ai, i, j, kk]
    return run(lambda s: ad(i+s, j, k)), run(lambda s: ad(i, j+s, k)), run(lambda s: fx(k+s))
for name, M in (('base', W & ~S), ('star', S)):
    out = []
    for ai, i, j, k in zip(*np.where(M)):
        u = U[ai, i, j, k]
        if name == 'base' and not (0.55 <= u <= 0.92): continue
        if name == 'star' and not (0.55 <= u <= 0.95): continue
        if name == 'star' and W[ai, i, j, k] and False: pass
        w = widths(M, ai, i, j, k)
        out.append((min(w), w, int(A1s[ai]), int(D0[i]), int(N0s[j]), int(N1s[k]), round(float(u), 2)))
    out.sort(key=lambda r: (-r[0], -sum(r[1])))
    print(name, len(out))
    for r in out[:int(__import__('os').environ.get('TOP',6))]: print('  ', r)
