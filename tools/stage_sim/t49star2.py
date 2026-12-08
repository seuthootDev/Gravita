# T49 별 자리(정확한 원판 래스터): WIN 계획 궤적의 매 2프레임 위치에서 반경 16+REACH(34) 안 칸 중심(12px)을 표시.
#  후보 = WIN 중 지나는 비율 lo~hi, 기본 해법(엔진 프레임 BASE)은 안 지남, 천체·정거장·Goal에서 떨어짐. 점수 = 지나는 A 수.
#  사용: python t49star2.py [lo hi]   (배치·해법은 t49c.LAY/BASE)
import sys, numpy as np, sim12 as S, t49c as T
lo = float(sys.argv[1]) if len(sys.argv) > 1 else 0.08; hi = float(sys.argv[2]) if len(sys.argv) > 2 else 0.35
LAY, LF, F = T.LAY, T.LF, T.F; C = 12; RR = 16 + S.REACH; wb = LAY['wb']
As = np.arange(0, 240, 4); o = S.run(LAY, LF+As, LF+As+F, L=LF, maxf=LF+900); cf = o['charge_f']
rows = np.array([(a, c+d, n, d) for a, c in zip(As, cf) if c >= 0 for d in range(0, 80, 2) for n in (15, 17, 19, 22)] + [(T.BASE[0]-LF, T.BASE[2], T.BASE[3]-T.BASE[2], -1)])
w = S.run(LAY, LF+rows[:, 0], LF+rows[:, 0]+F, A2=rows[:, 1], B2=rows[:, 1]+rows[:, 2], L=LF, maxf=LF+1800); win = np.nonzero(w['res'] == 1)[0]
R = rows[win]; print('wins', len(R), 'base win', R[-1, 3] == -1)
off = [(dx, dy) for dx in range(-3, 4) for dy in range(-3, 4) if np.hypot(dx*C, dy*C) <= RR]
H = np.zeros((wb[3]//C+1, wb[2]//C+1, len(R)), bool)
for s0 in range(0, len(R), 1500):
    r = R[s0:s0+1500]; t = S.run(LAY, LF+r[:, 0], LF+r[:, 0]+F, A2=r[:, 1], B2=r[:, 1]+r[:, 2], L=LF, maxf=LF+1800, trace=True)
    X = np.array([q[0] for q in t['tr']])[::2]; Y = np.array([q[1] for q in t['tr']])[::2]
    al = (np.arange(len(t['tr']))[::2][:, None] < (t['fr']-1)[None, :])
    gx0 = np.round(X/C).astype(int); gy0 = np.round(Y/C).astype(int)
    for dx, dy in off:
        gx = gx0+dx; gy = gy0+dy; ok = al & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
        ok &= np.hypot(gx*C - X, gy*C - Y) < RR
        fi, si = np.nonzero(ok); H[gy[fi, si], gx[fi, si], s0+si] = True
P = [p['p'] for p in LAY['planets']] + list(LAY['charger']); G = LAY['G']; out = []
for gy, gx in zip(*np.nonzero(H.any(2))):
    x, y = gx*C, gy*C; h = H[gy, gx]
    if h[-1] or not (lo <= h.mean() <= hi) or min(np.hypot(x-p[0], y-p[1]) for p in P) < 90 or np.hypot(x-G[0], y-G[1]) < 70: continue
    if x > 1020 and y > 600: continue
    out.append((len(set(R[h, 0].tolist())), round(float(h.mean()), 2), x, y, int(R[h, 3].min()), int(R[h, 3].max()), sorted(set(R[h, 2].tolist()))))
out.sort(key=lambda c: (-c[0], c[1]))
for c in out[:25]: print(c)
