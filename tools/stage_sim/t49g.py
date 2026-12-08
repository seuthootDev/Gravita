# T49 정밀 평가(Goal 넣음): 구간 1 계획 = 정거장을 먹는 (A, N>=F-6) 전부(A 간격 sa), × 둘째 추진 (cf + d, N2) 1~2프레임 격자.
#  모드 main|off|single (명령 하나 5분 이내로 나눔). WIN, 끔 WIN(자기장·정거장·M 제거·P1 제거), 한 구간 WIN(전체 A×N), 계획마다 WIN d·N2 범위. 사용: python t49g.py "<lay with G>" <mode> [sa] [dstep] [n2step] [dmax]
import sys, numpy as np, sim12 as S
lay = eval(sys.argv[1]); mode = sys.argv[2]; ar = [int(v) for v in sys.argv[3:]] + [4, 2, 1, 240][len(sys.argv)-3:]; sa, dst, n2st, dmax = ar[:4]
p1, M = lay['planets']; F = int(round(lay['fuel']*60)); MAXF = 1800
As = np.arange(0, 240, sa); lens = np.array([F])
AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
o = S.run(dict(lay, planets=[p1], G=None), A, A+N, maxf=900); h = o['charge_f'] >= 0
A1, N1, cf = A[h], N[h], o['charge_f'][h]
ds = np.arange(0, dmax, dst); n2s = np.arange(n2st, F+1, n2st)
R = np.array([(a, n, c+d, c+d+m, i) for i, (a, n, c) in enumerate(zip(A1, N1, cf)) for d in ds for m in n2s])
def wins(l, RR, **kw):
    out = np.zeros(len(RR), bool)
    for s in range(0, len(RR), 20000):
        r = RR[s:s+20000]; out[s:s+20000] = S.run(l, r[:, 0], r[:, 0]+r[:, 1], A2=r[:, 2], B2=r[:, 3], maxf=MAXF, **kw)['res'] == 1
    return out
AA, NN = np.meshgrid(np.arange(0, 300, sa//2 or 1), np.arange(0, F+1), indexing='ij')
single = np.stack([AA.ravel(), NN.ravel(), 0*AA.ravel(), 0*AA.ravel()], 1)
if mode == 'off':
    for nm, l, kw in (('magoff', lay, dict(ability_on=False)), ('choff', lay, dict(charger_on=False)), ('noM', dict(lay, planets=[p1]), {}), ('noP1', dict(lay, planets=[M]), {})):
        print(nm, 'combo WIN', wins(l, R, **kw).sum(), flush=True)
    sys.exit()
if mode == 'single':
    for nm, l, kw in (('on', lay, {}), ('magoff', lay, dict(ability_on=False)), ('noM', dict(lay, planets=[p1]), {}), ('noP1', dict(lay, planets=[M]), {})):
        print('single', nm, wins(l, single, **kw).sum(), flush=True)
    sys.exit()
W = wins(lay, R)
print('plans1', len(A1), 'combos', len(R), 'WIN', W.sum(), 'plans1 with WIN', len(set(R[W, 4].tolist())))
o = S.run(lay, [0], [0], maxf=MAXF); print('idle', o['res'], o['fr'])
for i in range(len(A1)):
    m = W & (R[:, 4] == i)
    d = R[m, 2] - cf[i]; n2 = R[m, 3] - R[m, 2]
    print('A %3d N %2d cf %3d: wins %4d' % (A1[i], N1[i], cf[i], m.sum()) + (' d %d..%d N2 %d..%d' % (d.min(), d.max(), n2.min(), n2.max()) if m.any() else ''))
