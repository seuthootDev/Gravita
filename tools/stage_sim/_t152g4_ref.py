# T152g 4th: refine star spot near given centre; base/star picked from full-dim wins (a1 free). python _t152g4_ref.py secs cx cy
import sys, json, math, time, numpy as np, t152g_g as f
g = f.g; o, l, S = json.load(open('t152g_c.json'))[0]; TK = f.tk(l); t0 = time.time(); cx, cy = float(sys.argv[2]), float(sys.argv[3])
G = np.meshgrid([260], np.arange(116, 136), np.arange(3, TK + 1), np.arange(0, 160, 2), np.arange(3, TK + 1), indexing='ij'); P = np.stack([a.ravel() for a in G], 1)
q = f.go(l, P.T); V = P[q['res'] == 1]; print('wins', len(V), flush=True)
def top(l, V, k, **kw): return sorted([(min(min(b), 12), sum(min(z, 15) for z in b), b, v) for _, b, v in g.pick(l, V, k, 500, **kw)], key=lambda z: (-z[0], -z[1]))
out = []
for dx in range(-30, 31, 10):
    for dy in range(-30, 31, 10):
        if time.time() - t0 > float(sys.argv[1]): break
        sp = (cx + dx, cy + dy); l2 = dict(l, star=sp)
        if math.dist(sp, l['G']) < 72 or math.dist(sp, l['planets'][0]['p']) < 72: continue
        got = f.go(l2, V.T)['got']; s = got.mean()
        if not (.5 <= s <= .9): continue
        st = top(l2, V[got], 15, got=True)[0]; bs = top(l2, V[~got], 15)[0]; bg = bool(f.go(l2, [[v] for v in bs[3]])['got'][0])
        out.append((min(st[0], bs[0]), sp, round(float(s), 2), st[2], st[3], bs[2], bs[3], bg)); print(out[-1], flush=True)
out.sort(key=lambda z: -z[0]); print('BEST'); [print(z) for z in out[:5]]
