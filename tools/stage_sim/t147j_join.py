# T147j 피날레 자리마다 전체 시뮬: 문을 안 거친 샛길 승리가 가장 적은 자리 → A로 든 입력의 Goal 비율이 100%인 둘째 박자(ph2) → B1. t147j_c.json에 F·B1·ph2·storms로 적음. python t147j_join.py [개수]
import sys, json, time, numpy as np, t147j_lay as LY, t147j_g as g
c = json.load(open('t147j_c.json')); l, S = c['l'], c['S']; P = json.load(open('t147j_place.json'))[:int(sys.argv[1]) if len(sys.argv) > 1 else 700]; t0 = time.time(); np.random.default_rng(3).shuffle(P)
XS = [g.fl_(LY.fine_X(l, S, 120, 900, k)) for k in (5, 8, 13)]; Y = [np.concatenate([a[i] for a in XS]) for i in range(5)]; q0 = g.go(dict(l, wb=(0, 0, 1340, 756)), Y); k = np.where(q0['w'])[0][::3]; sub = lambda i: [y[i] for y in Y]
far = dict(l, wb=(0, 0, 2160, 756)); q = g.go(far, Y, maxf=1200, trace=True); m = np.zeros(len(Y[0]), bool)
for a in q['tr'][::4]: m |= a[0] > 1340
nk = np.where(m & ~q0['w0'])[0]; print('A', len(k), 'crossers', len(nk), round(time.time() - t0))
if len(nk) > 6000: nk = nk[np.random.default_rng(0).permutation(len(nk))[:6000]]
R = []
for i, F in enumerate(P):
    if time.time() - t0 > 215: break
    z = LY.run(LY.base(l, F, (60., 700.), 210, []), sub(nk), 1500); R.append((int((z['res'] == 1).sum()), i))
R.sort(); print('tried', len(R), R[:12]); T = []
for s, i in R[:8]:
    F = P[i]; ps = [p for p in range(0, 240, 12) if (LY.run(LY.base(l, F, (60., 700.), p, []), sub(k), 1500)['res'] == 1).mean() >= .97]
    if ps: p = max((sum(min((a - p) % 240, (p - a) % 240) <= 48 for a in ps), p) for p in ps)[1]; T.append((s, i, p, len(ps)))
print(T); s, i, p, _ = T[0]; F = P[i]; c.update(F=F, ph2=p, storms=[]); C = LY.pick_b1(l, F, S); print(C[:5]); c['B1'] = C[0][1]; json.dump(c, open('t147j_c.json', 'w')); print(F)
