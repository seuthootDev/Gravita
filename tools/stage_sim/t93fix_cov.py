# INBOX 93: 떠나기만 한 길(웜홀 끔·플레어 끔)이 지나는 칸 — 안 지나는 칸 = 우회 없는 Goal 후보
import sys, json, numpy as np, sim33, t132c_lay as T, t93fix_loc as Q
s = json.loads(sys.argv[1]); Q.setl(s)
P = np.array([(n0, a, n1) for n0 in (14, 18, 22, 26, 30) for a in range(150, 320, 4) for n1 in range(2, 50, 3)])
l = T.lay(fuel=0.4, sun=dict(T.SUN, period=0), worm=False, G=None, pm=T.PM, tanker=None, seal=None)
cov = np.zeros((19, 36), int)
for part in np.array_split(np.arange(len(P)), 4):
    p = P[part]; r = sim33.run(l, 0*p[:, 0], p[:, 0], A2=p[:, 1], B2=p[:, 1]+p[:, 2], maxf=1300, trace=True); tr = r['tr']
    X = np.array([t[0] for t in tr]); Y = np.array([t[1] for t in tr])
    alive = np.arange(len(tr))[:, None] < np.where(r['res'] != 0, r['fr'], len(tr))[None, :]
    for k in range(len(p)):
        m = alive[:, k]; gx = np.clip((X[m, k]//40).astype(int), 0, 35); gy = np.clip((Y[m, k]//40).astype(int), 0, 18)
        c = np.zeros_like(cov, bool); c[gy, gx] = True; cov += c
for row in cov: print(''.join(' ' if v == 0 else ('.' if v < 20 else ('o' if v < 200 else '#')) for v in row))
