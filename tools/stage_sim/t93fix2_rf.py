# INBOX 93: 반사판 하나(Goal 둘레 접선) 격자 — 우회 수와 n6
import sys, time, numpy as np, t93fix2_lay as Y, t93fix_loc as Q, t93fix_full as F, t132c_lay as T
G = np.array(Y.S['G'], float); t0 = time.time(); res = []
dists = [float(v) for v in sys.argv[1].split(',')]; angs = range(int(sys.argv[2]), int(sys.argv[3])+1, int(sys.argv[4])); lens = [float(v) for v in sys.argv[5].split(',')]
for d in dists:
    for th in angs:
        for ln in lens:
            if time.time()-t0 > 260: break
            t = np.radians(th); p = G + d*np.array([np.cos(t), np.sin(t)])
            ex = {'refl': [{'p': [round(p[0]), round(p[1])], 'ang': float(t+np.pi/2), 'len': ln}]}
            Y.setup(None, ex); sc = Q.shortcut(Y.S)
            print("sc", sc, d, th, ln, flush=True)
            if sc <= 30:
                n6, mx, b = F.ev(tuple(Y.S['E']), lay_kw=dict(G=T.G, pm=T.PM)); res.append((sc, -n6, d, th, ln, mx)); print(sc, n6, mx, d, th, ln, ex, flush=True)
print(sorted(res)[:10], round(time.time()-t0))
