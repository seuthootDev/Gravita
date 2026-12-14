# INBOX 93: Goal 자리(반사판은 Goal 기준으로 같이 옮김) — 이긴 칸 수·캡슐 필요 칸 수·우회 수
import sys, time, json, numpy as np, t93fix2_lay as Y, t93fix2_win as Wn, t93fix_loc as Q, t132c_lay as T
t0 = time.time(); c, n2 = 6, 30
cands = json.loads(sys.argv[1])
for G in cands:
    if time.time()-t0 > 260: break
    s = dict(Y.S, G=G); ex = {'refl': [{'p': [G[0]-52, G[1]-30], 'ang': 2.618, 'len': 360}]}
    Y.setup(s, ex); sc = Q.shortcut(s)
    N0 = np.array([22, 24, 26]); A = np.arange(220, 276); N1 = np.arange(4, 50, 2)
    n0, a, n1 = (v.ravel() for v in np.meshgrid(N0, A, N1, indexing='ij'))
    on = Wn.play(258, n0, a, n1, c, n2); won = (on['res'] == 1) & (on['warped'] == 1)
    tk = T.TANKER; T.TANKER = None; off = Wn.play(258, n0, a, n1, c, n2); T.TANKER = tk; woff = (off['res'] == 1) & (off['warped'] == 1)
    print(G, 'win', int(won.sum()), 'need', int((won & ~woff).sum()), 'bypass', sc, round(time.time()-t0), flush=True)
