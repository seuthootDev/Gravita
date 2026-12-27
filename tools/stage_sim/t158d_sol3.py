# T158d 다섯째 바퀴: 세 층 해법 고르기(1f 띠). 층 1 = L만(L < 360), 층 2·3 = 고운 격자 축마다 연속 길이 큰 칸 -> 정확 띠 L·A·N(±40, N 1..탱크)
# python t158d_sol3.py <json> <i> [layers=123]
import sys, json, numpy as np, t158d_g as g, _t158d5_ev as E
l = json.load(open(sys.argv[1]))[int(sys.argv[2])]; lay = sys.argv[3] if len(sys.argv) > 3 else '123'; Am = l.get('_i', {}).get('Am', 300)
TG = {1: 17, 2: 17, 3: 1}
def run1(m, L, A, N): return g.go(l, [np.asarray(L), np.asarray(A), np.asarray(N)], m, 1100 if m == 3 else g.MF)['res'] == TG[m]
def band(ok, c):
    if not ok[c]: return 0
    a = c
    while a > 0 and ok[a-1]: a -= 1
    b = c
    while b < len(ok) - 1 and ok[b+1]: b += 1
    return b - a + 1
if '1' in lay:
    w = g.sweep(l, Ls=g.L1)['res'] == 17; Ls = np.nonzero(w[:360])[0]; best = max(Ls, key=lambda L: band(w, L) - abs(L - (L)) ) if len(Ls) else None
    runs = []; L = 0
    while L < 360:
        if w[L]: b = band(w, L); s = L
        else: L += 1; continue
        e = s
        while e + 1 < len(w) and w[e + 1]: e += 1
        runs.append((e - s + 1, s, e)); L = e + 1
    print('L1 runs (<360)', runs, 'tank', g.tk(l, 1))
for m in (2, 3):
    if str(m) not in lay: continue
    t = g.tk(l, m)
    if m == 2: G = g.grid2(l, sL=1); sA, sN, n0 = 6, 3, 3; Ls_ = 1
    else:
        Ls = np.arange(0, g.PER, 2); As = np.arange(0, Am, 5); Ns = np.r_[0, np.arange(3, t + 1, 2)]
        LL, AA, NN = [x.ravel() for x in np.meshgrid(Ls, As, Ns, indexing='ij')]; G = (g.go(l, [LL, AA, NN], 3, 1100)['res'] == 1).reshape(len(Ls), len(As), len(Ns)); sA, Ls_ = 5, 2
    S = np.minimum(np.minimum(E.runlen(G, 0)*Ls_, E.runlen(G, 1)*sA), E.runlen(G, 2)*(3 if m == 2 else 2))*G
    S[(360 + Ls_ - 1)//Ls_:] = 0; print('gridmax<360', int(S.max())); idx = np.argwhere(S >= max(5, S.max() - 6)); idx = idx[np.argsort(-S[tuple(idx.T)])][:30]; out = []
    for iL, iA, iN in idx:
        L, A = int(iL*Ls_), int(iA*sA); N = int(3 + iN*3) if m == 2 else int(Ns[iN]); r = np.arange(-40, 41)
        if N == 0: continue
        bL = band(run1(m, L + r, np.full(81, A), np.full(81, N)), 40); bA = band(run1(m, np.full(81, L), np.clip(A + r, 0, None), np.full(81, N)), 40)
        Nr = np.arange(1, t + 1); bN = band(run1(m, np.full(len(Nr), L), np.full(len(Nr), A), Nr), N - 1)
        out.append((min(bL, bA, bN), L, A, N, bL, bA, bN))
    out.sort(reverse=True); print('layer', m, 'tank', t, 'gridmax', int(S.max())); [print(' ', o) for o in out[:5]]
