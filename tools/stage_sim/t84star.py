# T84 Stage 49 별 자리(t82star 복사, 행성 둘, L × N, 빔 주기 240): WIN 계획(L 2프레임 × N 1프레임, 추진 = 출발과 동시)의 궤적이 지나는 점 중 일부 계획만 지나는 점.
#  좋은 별 = 별/WIN ≤ 0.35, 별 L 창(별 N ≥ 2개인 L 원형 연속) ≥ 20프레임, 꾹·저장 기본 후보(연료 70~95%) 중 별 안 먹는 계획이 남음.
#  사용: python t76bstar.py   (배치 = env T84, G 포함)
import os, json, numpy as np
from sim19 import run
from t84c import with_phase
lay = json.loads(os.environ['T84']); F = int(round(lay['fuel']*60)); R = 16 + 18; SMIN = 3  # env SMIN = 별 N 최소 개수
Ls = np.arange(0, 240, 2); Ns = np.arange(0, F + 1)
XS = []; YS = []; LW = []; NW = []
for L in Ls:
    o = run(with_phase(lay, L), np.zeros(len(Ns), int), Ns, L=0, maxf=1500, trace=True)
    idx = np.nonzero(o['res'] == 1)[0]
    if not len(idx): continue
    X = np.array([t[0] for t in o['tr']])[:, idx]; Y = np.array([t[1] for t in o['tr']])[:, idx]
    alive = np.arange(len(X))[:, None] < (o['fr'][idx] - 1)[None, :]
    X = np.where(alive, X, 1e9); Y = np.where(alive, Y, 1e9)
    T = 1500; X = np.pad(X, ((0, T - len(X)), (0, 0)), constant_values=1e9); Y = np.pad(Y, ((0, T - len(Y)), (0, 0)), constant_values=1e9)
    XS.append(X); YS.append(Y); LW += [L]*len(idx); NW += list(Ns[idx])
X = np.concatenate(XS, 1)[::2]; Y = np.concatenate(YS, 1)[::2]; Lw = np.array(LW); Nw = np.array(NW)
base_ok = (Nw >= 0.7*F) & (Nw <= 0.95*F)
G = lay['G']; PS = [p['p'] for p in lay['planets']]; out = []
for gx in range(120, 1100, 8):
    for gy in range(70, 470, 8):
        if np.hypot(gx - G[0], gy - G[1]) < 90 or min(np.hypot(gx - q[0], gy - q[1]) for q in PS) < 90: continue
        hit = (np.hypot(X - gx, Y - gy) < R).any(0)
        if hit.sum() < 10: continue
        frac = hit.sum()/len(Lw)
        if frac > 0.35 or not (base_ok & ~hit).any(): continue
        cnt = np.bincount(Lw[hit]//2, minlength=len(Ls)) >= int(os.environ.get("SMIN", 2)); c2 = np.concatenate([cnt, cnt])
        r = m = 0
        for c in c2: r = r + 1 if c else 0; m = max(m, min(r, len(Ls)))
        if m*2 < 20: continue
        hold = hit[Nw == F].mean() if (Nw == F).any() else 0
        out.append((m*2, round(frac, 3), gx, gy, int(hit.sum()), round(float(hold), 2), f'N {Nw[hit].min()}~{Nw[hit].max()} L {sorted(set(Lw[hit]))[:3]}..'))
out.sort(key=lambda t: (-t[0], t[1]))
print('WIN', len(Lw))
for t in out[:30]: print(t)
