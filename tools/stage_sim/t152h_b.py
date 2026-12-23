# T152h 셋째 바퀴: 해법 S0 둘레 띠를 넓히는 빠른 opt (ev 대신 bands만 + 창·방치·nd2 가벼운 검사).
# python t152h_b.py <in.json> <idx> <S0 json> <seed> <secs> → t152h_b<seed>.json (l, S)
import sys, json, time, copy, numpy as np, t152h_g as h, t152c_g as g
f, i, S0, seed, secs = sys.argv[1], int(sys.argv[2]), json.loads(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
r = np.random.default_rng(seed); o, l, S = json.load(open(f))[i]; t0 = time.time()
import os; E = float(os.environ.get('LWW', 100)); LM = float(os.environ.get('LWMIN', .17)); OGW = float(os.environ.get('OGW', 0))
def score(l, S0):
    best = (-1, None, None)
    for d1 in (-2, -1, 0, 1, 2):
        for d4 in (0, 6):
            S = list(S0); S[2] += d1; S[3] -= d1; S[4] += d4
            if S[2] < 1: continue
            b = g.bands(l, S); m = min(b[:4] + [b[4] + 4])
            if m > best[0]: best = (m, S, b)
    m, S, b = best
    if m < 5: return m - 100, S, b, {}
    one = lambda l_, S_: int(h.go(l_, [[x] for x in S_])['res'][0] == 1)
    nd2 = one(g.rm(l, ('turret', 0)), S); nws = one(h.nowm(l), S); n1s = one(l, [S[0], S[1], 0, S[2] + S[3], S[4]]); n2s = one(l, S[:4] + [0])
    if nd2 + nws + n1s + n2s: return m - 50, S, b, dict(nd2=nd2, nws=nws, n1s=n1s, n2s=n2s)
    X = h.X_(l, m=int(os.environ.get('XM', 60)), step=int(os.environ.get('XS', 48)), seed=int(os.environ.get('XSEED', 11))); w = h.Wn(l, X)[0]; n = max(1, int(w.sum())); lw = float(w.any(1).mean())
    nwf = float(h.Wn(h.nowm(l), X)[0].sum()/n); p2f = float(h.Wn(l, g.z(X, 4))[0].sum()/n); p1f = float(h.Wn(l, g.z(X, 2))[0].sum()/n)
    s = m - 30*max(0, lw - .33) - E*max(0, LM - lw) - 20*max(0, nwf - .05) - 20*max(0, p2f - .1) - 20*max(0, p1f - .1)
    og = h.ch(h.orig(l), X, w, n)[0]; s -= OGW*max(0, float(os.environ.get('OGT', .3)) - og)
    nd2 = dict(nwf=round(nwf, 2), p1f=round(p1f, 2), p2f=round(p2f, 2), og=round(og, 2))
    return s, S, b, dict(lw=round(lw, 3), **nd2)
cur = score(l, S0); print('start', cur, flush=True); it = 0
while time.time() - t0 < secs:
    it += 1; l2 = h.mut(l, r, r.choice([.3, 1, 2]))
    if not h.ok(l2): continue
    c = score(l2, cur[1])
    if c[0] > cur[0]: l, cur = l2, c; print(round(time.time() - t0), it, c, flush=True)
idl = g.idle(l, 6); print('end it', it, cur, 'idle', idl)
json.dump([(dict(s=cur[0], b=cur[2], idl=idl, **cur[3]), l, cur[1])], open(f't152h_b{seed}.json', 'w'))
