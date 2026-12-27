# 층 2 해법 띠: 고운 격자(L 1f, A 6, N 3)에서 축마다 연속 길이 -> 최소가 큰 칸 위에서 정확 띠(t158d_sol 방식)
import sys, json, numpy as np, t158d_g as g
l = json.load(open(sys.argv[1]))[int(sys.argv[2])]; G = g.grid2(l, sL=1); t = g.tk(l, 2)
def runlen(G, ax):
    R = np.zeros(G.shape, int); n = G.shape[ax]
    Gm = np.moveaxis(G, ax, 0); Rm = np.moveaxis(R, ax, 0); c = np.zeros(Gm.shape[1:], int)
    for i in range(n): c = np.where(Gm[i], c + 1, 0); Rm[i] = c
    for i in range(n - 2, -1, -1): Rm[i] = np.where(Gm[i] & Gm[i + 1], Rm[i + 1], Rm[i])
    return R
RL, RA, RN = runlen(G, 0), runlen(G, 1)*6, runlen(G, 2)*3; S = np.minimum(np.minimum(RL, RA), RN)*G
print('grid best', S.max(), 'cells>=6', int((S >= 6).sum()), 'of', int(G.sum()))
idx = np.argwhere(S >= max(5, S.max() - 2)); idx = idx[np.argsort(-S[tuple(idx.T)])][:40]
def run1(L, A, N): return g.go(l, [np.asarray(L), np.asarray(A), np.asarray(N)], 2)['res'] == 17
def band(ok, c):
    if not ok[c]: return 0
    a = c
    while a > 0 and ok[a-1]: a -= 1
    b = c
    while b < len(ok) - 1 and ok[b+1]: b += 1
    return b - a + 1
out = []
for iL, iA, iN in idx:
    L, A, N = int(iL), int(iA*6), int(3 + iN*3); r = np.arange(-40, 41)
    bL = band(run1(L + r, np.full(81, A), np.full(81, N)), 40); bA = band(run1(np.full(81, L), np.clip(A + r, 0, None), np.full(81, N)), 40)
    Nr = np.arange(1, t + 1); bN = band(run1(np.full(len(Nr), L), np.full(len(Nr), A), Nr), N - 1)
    out.append((min(bL, bA, bN), L, A, N, bL, bA, bN))
out.sort(reverse=True); [print(o) for o in out[:6]]
