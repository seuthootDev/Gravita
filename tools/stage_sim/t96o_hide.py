# T96o 탈출 궤적(굽이에서 밀기 A × N)이 지나는 자리 → 숨은 장소 후보(가장 많은 탈출 궤적이 반경 40 안을 지나는 맵 안 점).
#  사용: python t96o_hide.py dx dy pd inw fg side cls
import sys, numpy as np, t96o as K, t96o_b as B, t96o_rs as RS
p = [int(a) for a in sys.argv[1:8]]; c = RS.cfg(*p); l = B.lay(c); R, r0, w, Cn = K.entries(); row = Cn[RS._REP(Cn)]
ef = int(K.run(l, row[None], maxf=4000)['exit_f'][0])
AS = np.arange(-20, 49, 4); NS = np.array([6, 9, 12, 18, 24, 30]); A = np.repeat(ef + AS, len(NS)); Bn = A + np.tile(NS, len(AS)); n = len(A)
o = K.S.run(l, np.full(n, row[1]), np.full(n, row[2]), A3=A, B3=Bn, shift=np.full(n, row[0]), maxf=4000, trace=True)
tr = np.array([np.stack(t) for t in o['tr']]); e = np.where(o['res'] == 4)[0]; print('escape', len(e), '/', n)
q0 = K.run(l, row[None], maxf=4000, trace=True); t0 = np.array([np.stack(t) for t in q0['tr']])[:, :2, 0]
print('no-input', [(int(t0[f, 0]), int(t0[f, 1])) for f in range(ef, len(t0), 30)])
best = []
for x in range(1500, 2400, 20):
    for y in range(40, 740, 20):
        if np.hypot(x - c['G'][0], y - c['G'][1]) < 120 or np.hypot(t0[ef:, 0] - x, t0[ef:, 1] - y).min() < 110: continue
        hit = [np.hypot(tr[ef:, 0, k] - x, tr[ef:, 1, k] - y).min() < 40 for k in e]
        best.append((sum(hit), x, y))
best.sort(reverse=True); print(best[:10])
# 탈출 궤적 몇 개: 내림 + 0..240 프레임 자리
for k in e[::max(1, len(e)//5)]:
    print('A', int(A[k]-ef), 'N', int(Bn[k]-A[k]), [(int(tr[f, 0, k]), int(tr[f, 1, k])) for f in range(ef, min(ef+300, tr.shape[0]), 30)], K.NAMES[int(o['res'][k])], int(o['fr'][k]))
