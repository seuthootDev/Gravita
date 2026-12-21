# T147d 조작 띠 재기(robust.py adapt와 비슷): 해법 하나 둘레 ±9f 1f 걸음, 다음 밀기를 다시 맞춤. 본 맵 2 = (L, a, n, A2, N2), 본 맵 1 = (L, A, N).
import numpy as np, t147d_fast as fast
D = np.arange(-9, 10); Z = 9; R = np.array([-8, -4, 0, 4, 8])
def _band(ok):
    if not ok[Z]: return 0
    i = Z
    while i > 0 and ok[i-1]: i -= 1
    j = Z
    while j < len(ok)-1 and ok[j+1]: j += 1
    return j - i + 1
def sim(l, P, maxf=650, code=1, key=None):
    L, a, n, A, N = [np.asarray(x, int) for x in P]
    return fast._sim40b.run(l, a, a + n, L=0, maxf=maxf, A2=A, B2=A + N, shift=L % 240)
def bands2(l, S, tank=48, maxf=650):
    L, a, n, A, N = S; rows = []; tag = []
    def add(k, i, v): rows.append(v); tag.append((k, i))
    for i, d in enumerate(D):
        add(3, i, (L, a, n, A + d, N)); add(4, i, (L, a, n, A, N + d))
        for e in R:
            add(0, i, (L + d, a + e, n, A, N)); add(0, i, (L + d, a, n, A + e, N)); add(3, i, (L, a, n, A + d, N + e))
            for f in R: add(1, i, (L, a + d, n, A + e, N + f)); add(2, i, (L, a, n + d, A + e, N + f))
    P = np.array(rows).T; P[1] = np.maximum(P[1], 0); P[2] = np.maximum(P[2], 0); P[4] = np.clip(P[4], 0, np.maximum(tank - P[2], 0)); P[3] = np.maximum(P[3], P[1] + P[2])
    o = sim(l, P, maxf)['res'] == 1; H = np.zeros((5, len(D)), bool)
    for (k, i), w in zip(tag, o): H[k, i] |= w
    return [_band(h) for h in H]
def bands1(l, S, tank=60, maxf=650):
    L, a, n = S; rows = []; tag = []
    for i, d in enumerate(D):
        rows.append((L, a, n + d)); tag.append((2, i))
        for e in R: rows += [(L + d, a + e, n), (L, a + d, n + e)]; tag += [(0, i), (1, i)]
    P = np.array(rows).T; P[1] = np.maximum(P[1], 0); P[2] = np.clip(P[2], 0, tank)
    o = fast._sim40b.run(l, P[1], P[1] + P[2], L=0, maxf=maxf, shift=P[0] % 240)['res'] == 17; H = np.zeros((3, len(D)), bool)
    for (k, i), w in zip(tag, o): H[k, i] |= w
    return [_band(h) for h in H]
def nb(W):   # 이웃 수(중심 고르기)
    F = W.astype(int); S = F*2 + np.roll(F, 1, 0) + np.roll(F, -1, 0)
    for ax in (1, 2):
        z = np.zeros_like(F); sl = [slice(None)]*3; s2 = [slice(None)]*3; sl[ax] = slice(1, None); s2[ax] = slice(None, -1); z[tuple(sl)] += F[tuple(s2)]; z[tuple(s2)] += F[tuple(sl)]; S = S + z
    return np.where(W, S, -1)
def tops(W, k):
    S = nb(W).ravel(); return [np.unravel_index(i, W.shape) for i in np.argsort(-S)[:k] if S[i] > 0]
