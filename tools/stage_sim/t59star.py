# T59 별 자리 탐색: 길이별 궤적(태양 정지 → L 무관)을 한 번 구하고, 별 후보(12px)마다
# 별 good L(별 WIN 길이 연속 30 또는 꾹) 최장 창 ≥ 20, 기본(별 안 먹음) good 창이 별 창보다 넓은 자리.
# python t59star.py "<lay>" L0 L1 [step]
import sys, numpy as np, sim14 as S
from t59 import measure
from t40 import longest, good_row

lay = eval(sys.argv[1]); L0, L1 = int(sys.argv[2]), int(sys.argv[3]); step = int(sys.argv[4]) if len(sys.argv) > 4 else 2
m = measure(lay, L0, L1, step); W = m['W']; Ls = m['Ls']; F = m['F']; lens = m['lens']
o = S.run(dict(lay, sun=[dict(lay['sun'][0], period=0)]), np.zeros(F + 1, int), lens, L=0, maxf=1400, trace=True)
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
T = len(X); wl = np.where(o['res'] == 1, o['fr'], 0)
sun = lay['sun'][0]['p']; G = lay['G']; out = []
for sy in range(36, 620, 12):
    for sx in range(36, 1120, 12):
        if np.hypot(sx - sun[0], sy - sun[1]) < 112 or np.hypot(sx - G[0], sy - G[1]) < 70: continue
        if (sx < 400 and sy < 120) or (sx > 640 and sy > 440): continue
        d = (X - sx)**2 + (Y - sy)**2 < 34.0**2
        ts = np.where(d.any(0), np.argmax(d, 0), 10**9)
        got = ts < np.maximum(wl - 1, 0)
        if not got.any(): continue
        SW = W & got[None, :]; BW = W & ~got[None, :]
        gs = np.array([good_row(r) for r in SW]); gb = np.array([good_row(r) for r in BW])
        a = longest(Ls, gs); b = longest(Ls, gb)
        if a is None or b is None: continue
        wa = a[1] - a[0] + step; wb_ = b[1] - b[0] + step
        if wa < 24 or wb_ < 60: continue
        if SW.sum() / W.sum() > 0.35: continue
        out.append((wa, wb_, (sx, sy), a, b, int(got.sum()), int(SW.sum()), round(SW.sum() / W.sum(), 3)))
out.sort(key=lambda r: (r[0] / r[1] + r[7]))
for r in out[:25]: print(r)
print('n', len(out))
