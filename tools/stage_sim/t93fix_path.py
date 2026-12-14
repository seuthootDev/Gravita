# INBOX 93: 배치 JSON에서 대표 해법(가장 긴 n1 띠 가운데)을 찾아 출구 뒤 길·연료·n2 띠 보기
import os, sys, json, numpy as np, sim33, t132c_lay as T, t132c_loc as Lc, t93fix_loc as Q, t93fix_full as F
s = json.loads(sys.argv[1]); Q.setl(s); kw = dict(G=T.G, pm=T.PM)
Ls = list(range(0, 300, 30)); n6, mx, best = F.ev(T.E, Ls=Ls, lay_kw=kw)
G = np.array([(n0, a) for n0 in (18, 22, 26) for a in range(200, 300, 3)])
(L, k), v = max(best.items(), key=lambda t: t[1]); n0, a = G[k]
print('best L', L, 'n0', n0, 'a', a, 'run', v)
l = T.lay(fuel=Lc.F, **kw); lb = T.lay(fuel=Lc.F, sun=dict(T.SUN, period=0), tanker=None, seal=None, **kw)
for n1 in range(int(os.environ.get("N1A", 4)), int(os.environ.get("N1B", 45))):
    r = sim33.run(lb, np.array([0]), np.array([n0]), A2=np.array([a]), B2=np.array([a+n1]), maxf=800, trace=True); tr = r['tr']
    X = np.array([t[0] for t in tr])[:, 0]; Y = np.array([t[1] for t in tr])[:, 0]; FU = np.array([t[4] for t in tr])[:, 0]
    h = np.where(np.hypot(X-T.X[0], Y-T.X[1]) < 3)[0]
    if not len(h): continue
    w = h[0]; N2 = np.arange(0, 61, 2)
    rr = sim33.run(l, L+0*N2, L+n0+0*N2, A2=L+a+0*N2, B2=L+a+n1+0*N2, A3=L+w+6+0*N2, B3=L+w+6+N2, L=L, maxf=L+1800, trace=(n1 == 0))
    ok = N2[rr['res'] == 1]
    print('n1', n1, 'exit f', w, 'fuel at exit', round(float(FU[w]), 2), 'n2 wins', ok.tolist()[:3], '..', ok.tolist()[-2:] if len(ok) else '', 'res', np.unique(rr['res']).tolist())
