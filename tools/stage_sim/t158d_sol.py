# T158d 층 2 해법 고르기: 이긴 칸마다 L·A·N 1f 띠(그 자리를 품은 묶음 길이) -> 가장 작은 띠가 큰 칸. python t158d_sol.py <json> <i>
import sys, json, numpy as np, t158d_g as g
l = json.load(open(sys.argv[1]))[int(sys.argv[2])]; G = g.grid2(l, sL=2); t = g.tk(l, 2)
def run1(L, A, N): return g.go(l, [np.asarray(L), np.asarray(A), np.asarray(N)], 2)['res'] == 17
def band(ok, c):
    if not ok[c]: return 0
    a = c
    while a > 0 and ok[a-1]: a -= 1
    b = c
    while b < len(ok) - 1 and ok[b+1]: b += 1
    return b - a + 1
idx = np.argwhere(G); import os; idx = idx[idx[:, 0]*2 < int(os.environ.get("LMAX", 360))]; rng = np.random.default_rng(0); idx = idx[rng.permutation(len(idx))[:400]]; out = []
for iL, iA, iN in idx:
    L, A, N = int(iL*2), int(iA*6), int(3 + iN*3); r = np.arange(-40, 41)
    bL = band(run1(L + r, np.full(81, A), np.full(81, N)), 40); bA = band(run1(np.full(81, L), np.clip(A + r, 0, None), np.full(81, N)), 40)
    Nr = np.arange(1, t + 1); bN = band(run1(np.full(len(Nr), L), np.full(len(Nr), A), Nr), N - 1)
    out.append((min(bL, bA, bN), L, A, N, bL, bA, bN))
out.sort(reverse=True); print('tank', t); [print(o) for o in out[:8]]
