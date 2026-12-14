# INBOX 93: 떠나는 때 a 훑기(L n0 n1 c n2 고정) — a마다 결과 코드(1 WIN·2 몸 충돌·4 맵 밖·8 HEAT·10 코로나/플레어)
import sys, numpy as np, sim33, t93fix_lay, t132c_lay as T, t132c_loc as Lc
L, n0, n1, c, n2 = map(int, sys.argv[1:6])
lb = T.lay(fuel=Lc.F, sun=dict(T.SUN, period=0), tanker=None, seal=None, G=T.G, pm=T.PM); l = T.lay(fuel=Lc.F, G=T.G, pm=T.PM)
s = ''
for a in range(150, 400, 2):
    r = sim33.run(lb, np.array([0]), np.array([n0]), A2=np.array([a]), B2=np.array([a+n1]), maxf=900, trace=True); tr = r['tr']
    X = np.array([t[0] for t in tr])[:, 0]; Y = np.array([t[1] for t in tr])[:, 0]; h = np.where(np.hypot(X-T.X[0], Y-T.X[1]) < 3)[0]
    w = int(h[0]) if len(h) else 2000
    rr = sim33.run(l, np.array([L]), np.array([L+n0]), A2=np.array([L+a]), B2=np.array([L+a+n1]), A3=np.array([L+w+c]), B3=np.array([L+w+c+n2]), L=L, maxf=L+2000)
    s += f"{a}:{rr['res'][0]}{'w' if rr['warped'][0] else ''}({rr['peak_heat'][0]:.2f}) "
print(s)
