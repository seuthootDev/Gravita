# INBOX 93: Goal 자리 훑기 — 우회(방치·한 번·떠나기만 WIN) 0인 자리만 남기고 n6 평가
import sys, json, time, numpy as np, t132c_lay as T, t93fix_loc as Q, t93fix_full as F
s0 = json.loads(sys.argv[1]); t0 = time.time(); ok = []
xs = range(int(sys.argv[2]), int(sys.argv[3]), 40); ys = range(int(sys.argv[4]), int(sys.argv[5]), 40)
for gx in xs:
    for gy in ys:
        s = dict(s0, G=[gx, gy]); d = lambda p: np.hypot(gx-p[0], gy-p[1])
        if d(s['PM']) < 90 or d(s['S']) < 175 or d(s['X']) < 120 or d(s['SPR']) < 200: continue
        Q.setl(s)
        sc = Q.shortcut(s)
        if sc <= 12: ok.append((gx, gy))
print('no-shortcut G', len(ok), round(time.time()-t0), flush=True)
res = []
for g in ok:
    if time.time()-t0 > 270: break
    s = dict(s0, G=list(g)); Q.setl(s); n6, mx, b = F.ev(tuple(s['E']), lay_kw=dict(G=T.G, pm=T.PM)); res.append((n6, mx, g))
res.sort(reverse=True); print(res[:10])
