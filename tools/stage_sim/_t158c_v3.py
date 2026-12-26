# T158c 층 3 후보 확인: 창(고운) · 이긴 칸 중 출구 뒤 밀기 시작 비율(링 판단 ⑤) · ◆ 없이·● 없이 · 층 1·2 Goal · TGF·거대 플레어 관여 · 연료
import sys, json, numpy as np, t158c_g as g, t158c_g3 as g3
C = json.load(open(sys.argv[1]))
for ci, l in enumerate(C):
    Am = l['_i']['Am']; G, Ls, As, Ns = g3.grid3(l, Am, sL=8, sA=6, sN=3); w = float(G.any(axis=(1, 2)).mean()); n = int(G.sum())
    q, _ = g.go(l, [Ls, 0, 0], 3, 900, trace=True), None; tr = q['tr']; ex = l['WO'][1]; kex = np.full(len(Ls), 10**6)
    for j in range(len(Ls)):
        for f in range(len(tr)):
            if abs(tr[f][0][j] - ex[0]) < 24 and abs(tr[f][1][j] - ex[1]) < 24: kex[j] = f; break
    idx = np.argwhere(G); after = float(np.mean([As[a] >= kex[i] for i, a, _ in idx])) if len(idx) else 0
    nW = int(g3.grid3(l, Am, elB=None)[0].sum()); nH = int(g3.grid3(l, Am, elA=None)[0].sum())
    g1 = int((g.go(l, [np.repeat(g.LC, 27*12), np.tile(np.repeat(np.arange(0, 216, 8), 12), len(g.LC)), np.tile(np.arange(3, 39, 3), len(g.LC)*27)], 1, 900)['res'] == 1).sum())
    g2 = int((g.go(l, [np.repeat(g.LC, 27*12), np.tile(np.repeat(np.arange(0, 216, 8), 12), len(g.LC)), np.tile(np.arange(3, 39, 3), len(g.LC)*27)], 2, 900)['res'] == 1).sum())
    iT = int((G ^ g3.grid3(l, Am, sA=6, sN=3, off=(('planets', 2),))[0]).sum())/max(1, n); iM = int((G ^ g3.grid3(l, Am, sA=6, sN=3, off=(('planets', 1),))[0]).sum())/max(1, n)
    print(ci, 'w3', round(w, 3), 'n', n, 'afterExit', round(after, 2), 'noWorm', nW, 'noHU', nH, 'L1goal', g1, 'L2goal', g2, 'invTGF', round(iT, 2), 'invMGR', round(iM, 2), 'WO', l['WO'], 'G', l['G'], flush=True)
