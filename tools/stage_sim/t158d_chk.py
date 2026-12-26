# T158d 층 1·2 통과본 확인(고운 격자): 층 1 창·띠·관여, 층 2 창(L 1f)·● 없이 0(L 2f)·방치 0·L 띠, 이긴 칸 A·N 폭. python t158d_chk.py t158d_l2_<s>.json
import sys, json, numpy as np, t158d_g as g
for i, l in enumerate(json.load(open(sys.argv[1]))):
    w1 = g.sweep(l, Ls=g.L1)['res'] == 17
    G = g.grid2(l, sL=1); wl = G.any(axis=(1, 2)); G0 = g.grid2(l, sL=2, elA=None)
    idle = int((g.sweep(l, 2, 1400, Ls=g.L1)['res'] == 17).sum())
    # 해법 후보: L < 360 중 이긴 (A,N) 칸이 가장 많은 L, 그 L에서 이긴 칸 가운데
    cnt = G.sum(axis=(1, 2)); L = int(np.argmax(np.where(np.arange(g.PER) < 360, cnt, -1))); idx = np.argwhere(G[L])
    print(i, 'w1', round(g.window(w1), 3), 'b1', g.bands(w1)[:3], '| w2', round(float(wl.mean()), 3), 'b2', g.bands(wl)[:3], 'noA', int(G0.sum()), 'idle', idle,
          '| L', L, 'cells', int(cnt[L]), 'A', (idx[:, 0].min()*6, idx[:, 0].max()*6) if len(idx) else None, 'N', (3 + idx[:, 1].min()*3, 3 + idx[:, 1].max()*3) if len(idx) else None, 'tank', g.tk(l, 2), flush=True)
