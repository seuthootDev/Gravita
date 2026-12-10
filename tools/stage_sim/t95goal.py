# T95 Goal 자리 훑기: 배치(env T95, G 무시)의 궤적을 L마다 한 번 돌려(trace) 후보 Goal 점마다 WIN(죽기 전 거리 < 26+REACH)을 센다.
#  출력: Goal 점마다 총 WIN · 톡(N 1~TAP) WIN · 연료 2/3 이상 WIN · 출발 창(원형, L 표본).
import os, sys, json, numpy as np
from sim21 import run, REACH
LAY = json.loads(os.environ['T95']); NF = int(round(LAY['fuel']*60)); TAP = int(os.environ.get('TAP', 5))
Ls = np.arange(int(os.environ.get('LMIN', 0)), 300, int(os.environ.get('LST', 12))); As = np.arange(0, 121, int(os.environ.get('AST', 6))); Ns = np.arange(0, NF + 1)
gx0, gx1, gy0, gy1, gs = (int(v) for v in os.environ.get('BOX', '480,620,430,560,12').split(','))
GX, GY = np.meshgrid(np.arange(gx0, gx1 + 1, gs), np.arange(gy0, gy1 + 1, gs)); GX = GX.ravel(); GY = GY.ravel()
_g = LAY['geo'][0]; _k = (np.hypot(GX - _g['p'][0], GY - _g['p'][1]) > _g['r'] + 30) & ~((GX > 560) & (GY > 470)); GX = GX[_k]; GY = GY[_k]
AA, NN = (v.ravel() for v in np.meshgrid(As, Ns, indexing='ij'))
HIT = np.zeros((len(GX), len(Ls), len(As), len(Ns)), bool)
for i, L in enumerate(Ls):
    o = run(dict(LAY, G=None), AA, AA + NN, L=0, maxf=800, trace=True, shift=np.full(len(AA), L))
    dead = o['fr']; dm = np.full((len(GX), len(AA)), 1e9)
    for f, (x, y, *_) in enumerate(o['tr']):
        al = (dead == 0) | (f < dead - 1)
        d = np.hypot(x[None] - GX[:, None], y[None] - GY[:, None]); dm = np.where(al[None], np.minimum(dm, d), dm)
    HIT[:, i] = (dm < 26 + REACH).reshape(len(GX), len(As), len(Ns))
def circ(ok):
    n = len(ok); b = r = 0
    if ok.all(): return n
    for k in range(2*n): r = r + 1 if ok[k % n] else 0; b = max(b, min(r, n))
    return b
rows = []
for g in range(len(GX)):
    H = HIT[g]; tot = int(H.sum()); tap = int(H[:, :, 1:TAP+1].sum()); idle = int(H[:, :, 0].sum()); hi = int(H[:, :, int(NF*2/3):].sum())
    w = circ(H.any((1, 2)))*(Ls[1]-Ls[0])
    rows.append((tap, idle, -hi, GX[g], GY[g], tot, w))
rows.sort(key=lambda r: (r[0] + r[1] > 0, -r[5]))
for r in rows[:25]: print(f'G ({r[3]},{r[4]}) 톡 {r[0]} 방치 {r[1]} 2/3이상 {-r[2]} 총 {r[5]} 창 {r[6]}')
