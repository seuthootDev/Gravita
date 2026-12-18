# T137j 웜홀 입구(임시 Goal) 도착 상태 모으기: 격자 WIN 칸마다 (도착 frame, 자리, 속도, good). python t137j_ent.py <layout> <out.npz> [st]
import sys, json, numpy as np, sim35, t137j_g as S
l = json.load(open(sys.argv[1])); st = tuple(int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '3,2,1').split(','))
LS = np.arange(0, S.PER, st[0]); AS = np.arange(0, S.AMAX, st[1]); NS = np.arange(0, S.nmax(l) + 1, st[2]); a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel()
rows = []
for L in LS:
    q = sim35.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + 1500)
    w = np.where((q['res'] == 1) & (n > 0))[0]
    if not len(w): continue
    q2 = sim35.run(l, L + a[w], L + a[w] + n[w], L=int(L), maxf=int(L) + 1500, trace=True)
    X = np.array([t[0] for t in q2['tr']]); Y = np.array([t[1] for t in q2['tr']])
    for i, e in enumerate(w):
        f = int(q2["fr"][i]) - int(L) - 1; f = min(f, len(X) - 1)
        good = q2['bounces'][i] > 0 and q2['peak_heat'][i] > 0 and q2['wind_f'][i] > 0
        rows.append((int(L), int(a[e]), int(n[e]), int(q2['fr'][i]), X[f, i], Y[f, i], (X[f, i] - X[f - 1, i])*60, (Y[f, i] - Y[f - 1, i])*60, good, q2['used'][i]))
R = np.array(rows, float); np.save(sys.argv[2], R)
g = R[R[:, 8] > 0]; print('wins', len(R), 'good', len(g))
for c, nm in ((6, 'vx'), (7, 'vy')): print(nm, np.percentile(g[:, c], [0, 5, 50, 95, 100]).round(1))
sp = np.hypot(g[:, 6], g[:, 7]); an = np.degrees(np.arctan2(g[:, 7], g[:, 6])); print('speed', np.percentile(sp, [0, 5, 50, 95, 100]).round(1), 'ang', np.percentile(an, [0, 5, 50, 95, 100]).round(1))
print('frame mod 300', np.percentile(g[:, 3] % 300, [0, 25, 50, 75, 100]))
