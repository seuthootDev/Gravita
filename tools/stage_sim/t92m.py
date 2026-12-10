# T92 Stage 51 Goal·별 자리 고르기(배치 고정, sim20). 12px 칸, 궤적 칸을 Goal 판정 반경(26 + REACH = 44)만큼 팽창해
#  "그 칸에 Goal을 두면 이 (L, N)이 닿는다"를 근사한다(죽은 뒤 제외, 판정 순서 무시 → 최종은 t92c로 재검).
#  칸마다: 좋은 L 원형 창(WIN N 연속 ≥ 30 또는 꾹), 좋은 L의 WIN N 비율, N 범위(최소~최대 평균), 꾹 비율.
#  사용: T92='<json>' python t92m.py [minwin] [maxfrac]   → 조건에 맞는 칸 상위 표
import os, sys, json, numpy as np
from sim20 import run
from t92g import with_phase

C = 12; NX, NY = 96, 54; R = 44.0
LAY = json.loads(os.environ['T92'])
minwin = int(sys.argv[1]) if len(sys.argv) > 1 else 120; maxfrac = float(sys.argv[2]) if len(sys.argv) > 2 else 0.6
NF = int(round(LAY['fuel']*60)); Ns = np.arange(0, NF + 1); LST = 3; Ls = np.arange(0, 300, LST)
k = int(np.ceil(R/C)); DISK = [(dy, dx) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if np.hypot(dx, dy)*C <= R]
from t92g import with_item


def cover(lay, Ls):
  M = np.zeros((len(Ls), len(Ns), NY, NX), bool)
  for i, L in enumerate(Ls):
    o = run(dict(with_phase(lay, L), G=None, star=None), np.zeros(len(Ns), int), Ns, L=0, maxf=1300, trace=True)
    V = np.zeros((len(Ns), NY, NX), bool); dead = o['fr']
    for f, (x, y, *_) in enumerate(o['tr']):
        alive = (dead == 0) | (f < dead - 1)
        ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C); idx = np.where(ins)[0]
        V[idx, (y[idx]//C).astype(int), (x[idx]//C).astype(int)] = True
    D = np.zeros_like(V)
    for dy, dx in DISK: D |= np.roll(np.roll(V, dy, 1), dx, 2)
    M[i] = D
  return M.reshape(len(Ls), len(Ns), -1)


M = cover(LAY, Ls)
OFF = cover(with_item(LAY, 0, 'ability_off'), Ls[::4]).any((0, 1)) | cover(with_item(LAY, 1, 'ability_off'), Ls[::4]).any((0, 1))
run_ = np.zeros((len(Ls), M.shape[2]), int)
for i in range(len(Ls)):
    r = np.zeros(M.shape[2], int)
    for j in range(len(Ns)): r = np.where(M[i, j], r + 1, 0); run_[i] = np.maximum(run_[i], r)
good = (run_ >= 30) | M[:, -1, :]
g2 = np.concatenate([good, good]); best = np.zeros(M.shape[2], int); r = np.zeros(M.shape[2], int)
for i in range(len(g2)): r = np.where(g2[i], r + 1, 0); best = np.maximum(best, r)
best = np.minimum(best, len(Ls))*LST
frac = (M.mean(1)*good).sum(0)/np.maximum(1, good.sum(0)); hold = (M[:, -1, :] & good).sum(0)/np.maximum(1, good.sum(0))
nmin = np.array([np.mean([np.argmax(M[i, :, c]) for i in range(len(Ls)) if good[i, c]]) if good[:, c].any() else -1 for c in range(M.shape[2])])
rows = []
for c in range(M.shape[2]):
    x, y = (c % NX)*C + 6, (c//NX)*C + 6
    if not (70 < x < 1080 and 70 < y < 470) or (x < 380 and y < 130): continue
    if any(np.hypot(x - p['p'][0], y - p['p'][1]) < PL + 40 for p, PL in [(p, {0: 40, 1: 50, 2: 62}[p['cls']]) for p in LAY['planets']]): continue
    if M[:, 0, c].any() or OFF[c]: continue
    if best[c] >= minwin and frac[c] <= maxfrac: rows.append((best[c], round(frac[c], 2), round(hold[c], 2), round(nmin[c], 1), x, y))
rows.sort(key=lambda t: (t[1], -t[0]))
for t in rows[:40]: print('창', t[0], 'N비율', t[1], '꾹', t[2], 'N최소', t[3], 'Goal', (t[4], t[5]))
print(len(rows), '칸')
