# INBOX 93: 배치 JSON·조작(L n0 a n1 c n2)으로 길 점(20f마다)·급유선/봉인 위치·결과
import sys, json, numpy as np, sim33, t132c_lay as T, t132c_loc as Lc, t93fix_loc as Q
s = json.loads(sys.argv[1]); Q.setl(s); L, n0, a, n1, c, n2 = map(int, sys.argv[2:8])
l = T.lay(fuel=Lc.F, G=T.G, pm=T.PM); print('tanker', np.round(T.TANKER['p']), round(T.TANKER['aim']), 'seal', np.round(T.SEAL['p']))
lb = T.lay(fuel=Lc.F, sun=dict(T.SUN, period=0), tanker=None, seal=None, G=T.G, pm=T.PM)
r = sim33.run(lb, np.array([0]), np.array([n0]), A2=np.array([a]), B2=np.array([a+n1]), maxf=800, trace=True); tr = r['tr']
X = np.array([t[0] for t in tr])[:, 0]; Y = np.array([t[1] for t in tr])[:, 0]; w = int(np.where(np.hypot(X-T.X[0], Y-T.X[1]) < 3)[0][0])
r = sim33.run(l, np.array([L]), np.array([L+n0]), A2=np.array([L+a]), B2=np.array([L+a+n1]), A3=np.array([L+w+c]), B3=np.array([L+w+c+n2]), L=L, maxf=L+1800, trace=True)
tr = r['tr']; print('exit f', w, 'res', r['res'][0], 'fr', r['fr'][0], 'cap', r['cap_n'][0], 'seal', r['seal_n'][0], 'used', round(float(r['used'][0]), 2))
for f in range(0, len(tr), 20): print(f + L, int(tr[f][0][0]), int(tr[f][1][0]), round(float(tr[f][4][0]), 2), end=' | ')
