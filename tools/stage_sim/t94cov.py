# T94 Stage 53 Goal 칸 고르기(t93cov 복사, env T94): 제외 = 자기장 행성 무효·중력 끔이 기본의 1/3 넘게 닿음. 출력 끝 = 마그네타 무효(지름길) 닿는 비율
# (원본) T92 Stage 51 Goal 칸 고르기(배치 고정, sim20): 궤적 칸을 Goal 판정 반경 44만큼 팽창해 "그 칸에 Goal을 두면 (L, A, N)이 닿는다"를 근사.
#  A = 출발 뒤 밀기 시작 프레임, N = 길이. 칸마다: 좋은 L(어떤 A에서 WIN N 연속 ≥ 30프레임 또는 꾹) 원형 창, 바로 밀기(A 0) WIN 비율,
#  좋은 A 범위. 제외 = 방치 닿음·블루 끔·마그네타 끔 닿음. 사용: T92='<json>' python t92cov.py [minwin]
import os, sys, json, numpy as np
from sim20 import run
from t92g import with_phase, with_item
C = 12; NX, NY = 96, 54; R = 44.0
LAY = json.loads(os.environ['T94']); minwin = int(sys.argv[1]) if len(sys.argv) > 1 else 60
NF = int(round(LAY['fuel']*60)); LST = 5; Ls = np.arange(0, 300, LST)
As = np.arange(0, 161, 10); NST = 3; Ns = np.arange(0, NF + 1, NST)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
k = int(np.ceil(R/C)); DISK = [(dy, dx) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if np.hypot(dx, dy)*C <= R]


def cover(lay, Ls, **kw):
    M = np.zeros((len(Ls), len(AA), NY*NX), bool)
    for i, L in enumerate(Ls):
        o = run(dict(with_phase(lay, L), G=None, star=None), AA, AA + NN, L=0, maxf=900, trace=True, **kw)
        V = np.zeros((len(AA), NY, NX), bool); dead = o['fr']
        for f, (x, y, *_) in enumerate(o['tr']):
            alive = (dead == 0) | (f < dead - 1)
            ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C); idx = np.where(ins)[0]
            V[idx, (y[idx]//C).astype(int), (x[idx]//C).astype(int)] = True
        D = np.zeros_like(V)
        for dy, dx in DISK: D |= np.roll(np.roll(V, dy, 1), dx, 2)
        M[i] = D.reshape(len(AA), -1)
    return M


M = cover(LAY, Ls).reshape(len(Ls), len(As), len(Ns), -1)
def offc(lay, **kw):
    return cover(lay, Ls[::6], **kw).sum((0, 1))
BASEC = M[::6].reshape(len(Ls[::6]), len(AA), -1).sum((0, 1)) if False else M[::6].sum((0, 1, 2))
OFF = (offc(with_item(LAY, 1, 'ability_off')) > BASEC/3) | (offc(LAY, grav=False) > BASEC/3)  # 끔이 기본의 1/3 넘게 닿으면 제외
SHORT = offc(with_item(LAY, 0, 'ability_off'))/np.maximum(1, BASEC)  # 마그네타 무효 / 기본
idle = M[:, :, 0, :].any((0, 1)); tap = M[:, :, 1, :].any((0, 1))
run_ = np.zeros((len(Ls), len(As), M.shape[3]), int)
for j in range(len(Ns)):
    r = M[:, :, j, :]
    run_ = np.where(r, (run_ if j == 0 else run_) , run_)
cur = np.zeros((len(Ls), len(As), M.shape[3]), int); mx = cur.copy()
for j in range(len(Ns)): cur = np.where(M[:, :, j, :], cur + 1, 0); mx = np.maximum(mx, cur)
goodLA = (mx*NST >= int(os.environ.get('NRUN', 30))) | M[:, :, -1, :]
goodL = goodLA.any(1)
g2 = np.concatenate([goodL, goodL]); best = np.zeros(M.shape[3], int); r = np.zeros(M.shape[3], int)
for i in range(len(g2)): r = np.where(g2[i], r + 1, 0); best = np.maximum(best, r)
best = np.minimum(best, len(Ls))*LST
a0 = (M[:, 0, :, :].sum((0, 1)))/np.maximum(1, M.sum((0, 1, 2)))
amin = np.array([As[goodLA[:, :, c].any(0)].min() if goodLA[:, :, c].any() else -1 for c in range(M.shape[3])])
amax = np.array([As[goodLA[:, :, c].any(0)].max() if goodLA[:, :, c].any() else -1 for c in range(M.shape[3])])
rows = []
for c in range(M.shape[3]):
    x, y = (c % NX)*C + 6, (c//NX)*C + 6
    if not (70 < x < 1080 and 70 < y < 580) or (x < 380 and y < 130): continue
    if any(np.hypot(x - p['p'][0], y - p['p'][1]) < 110 for p in LAY['planets']): continue
    if idle[c] or OFF[c] or tap[c]: continue
    if (x > 560 and y > 470): continue
    if best[c] >= minwin: rows.append((best[c], round(float(a0[c]), 2), amin[c], amax[c], x, y, round(float(SHORT[c]), 2)))
rows.sort(key=lambda t: -(t[3] - t[2]))
for t in rows[:40]: print('창', t[0], 'A0비율', t[1], '좋은A', t[2], '~', t[3], 'Goal', (t[4], t[5]), '무효/기본', t[6])
print(len(rows), '칸')
if os.environ.get('DBG'):
    inb = np.array([(70 < (c % NX)*C + 6 < 1080) and (70 < (c//NX)*C + 6 < 470) for c in range(M.shape[3])])
    print('in', inb.sum(), 'idle', (idle & inb).sum(), 'OFF', (OFF & inb).sum(), 'tap', (tap & inb).sum(), 'best>=60', ((best >= 60) & inb).sum(), 'best>0', ((best > 0) & inb).sum())
print('--- 지름길(무효/기본 ≥ SMIN) 칸, 창 순')
SM = float(os.environ.get('SMIN', 0.5))
for t in sorted([t for t in rows if t[6] >= SM], key=lambda t: -t[0])[:30]: print('창', t[0], 'A0비율', t[1], '좋은A', t[2], '~', t[3], 'Goal', (t[4], t[5]), '무효/기본', t[6])
