# T95 별 자리 훑기(env T95, G 있음): L(LMIN~LMAX) × A × N 궤적을 L마다 trace로 돌려 후보 별 점(24px)마다 별 WIN을 센다.
#  출력: 별 점마다 별 WIN 수 · 별/WIN · 별 L 창 · 저장 기본 해법(env SOL="L,A,N")이 별을 먹는지.
import os, sys, json, numpy as np
from sim21 import run, REACH
LAY = json.loads(os.environ['T95']); NF = int(round(LAY['fuel']*60))
Ls = np.arange(int(os.environ.get('LMIN', 0)), int(os.environ.get('LMAX', 299)) + 1, int(os.environ.get('LST', 6)))
As = np.arange(0, 121, int(os.environ.get('AST', 3))); Ns = np.arange(0, NF + 1)
SL, SA, SN = (int(v) for v in os.environ['SOL'].split(','))
GX, GY = np.meshgrid(np.arange(60, 1100, 24), np.arange(60, 600, 24)); GX = GX.ravel(); GY = GY.ravel()
keep = np.ones(len(GX), bool)
for p in LAY['planets']: keep &= np.hypot(GX - p['p'][0], GY - p['p'][1]) > 75
keep &= np.hypot(GX - LAY['G'][0], GY - LAY['G'][1]) > 60
GX = GX[keep]; GY = GY[keep]
AA, NN = (v.ravel() for v in np.meshgrid(As, Ns, indexing='ij'))
R2 = 16 + REACH
def passes(L, A, N):
    o = run(LAY, A, A + N, L=0, maxf=900, trace=True, shift=np.full(len(A), L))
    win = o['res'] == 1; dead = o['fr']; hit = np.zeros((len(GX), len(A)), bool)
    for f, (x, y, *_) in enumerate(o['tr']):
        al = (dead == 0) | (f < dead)
        if not al.any(): break
        idx = np.where(al)[0]
        hit[:, idx] |= np.hypot(x[idx][None] - GX[:, None], y[idx][None] - GY[:, None]) < R2
    return win, hit
SW = np.zeros((len(GX), len(Ls)), int); WN = 0
for i, L in enumerate(Ls):
    win, hit = passes(L, AA, NN); WN += win.sum(); SW[:, i] = (hit & win[None]).sum(1)
_, h0 = passes(SL, np.array([SA]), np.array([SN]))
def circ(ok):
    n = len(ok); b = r = 0
    for k in range(2*n): r = r + 1 if ok[k % n] else 0; b = max(b, min(r, n))
    return b
st = Ls[1] - Ls[0]; rows = []
for g in range(len(GX)):
    if h0[g, 0] or SW[g].sum() == 0: continue
    rows.append((circ(SW[g] > 0)*st, int(SW[g].sum()), GX[g], GY[g]))
rows.sort(key=lambda r: (-r[0], -r[1]))
print('WIN', WN)
for r in rows[:30]: print(f'별 ({r[2]},{r[3]}) 별 창 {r[0]} 별 WIN {r[1]} 별/WIN {r[1]/WN:.3f}')
