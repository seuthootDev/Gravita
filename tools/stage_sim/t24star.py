# T24 별 자리 탐색: WIN 궤적(출발 L × 길이, 1프레임 간격) 중 일부만 지나는 점.
import sys, numpy as np, sim11 as S
from scipy.ndimage import binary_erosion, label
lay = eval(sys.argv[1]); L0, L1 = eval(sys.argv[2])
F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1)
Ls = np.arange(L0, L1); WIN = np.zeros((len(Ls), len(lens)), bool); TR = {}
for i, L in enumerate(Ls):
    o = S.run(lay, np.full(len(lens), L), L+lens, L=int(L), maxf=int(L)+900, trace=True)
    WIN[i] = o['res'] == 1
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    TR[i] = (X, Y, o['fr'])
print('wins', WIN.sum())
xs = np.arange(300, 1100, 16); ys = np.arange(60, 560, 16); best = []
for sx in xs:
    for sy in ys:
        if np.hypot(sx-lay['G'][0], sy-lay['G'][1]) < 110: continue
        if np.hypot(sx-lay['pulsar'][0]['p'][0], sy-lay['pulsar'][0]['p'][1]) < 60: continue
        H = np.zeros_like(WIN)
        for i in range(len(Ls)):
            X, Y, fr = TR[i]; alive = np.arange(len(X))[:, None] < np.where(fr > 0, fr-1, len(X))[None, :]
            d = np.hypot(X-sx, Y-sy) < 34
            H[i] = (d & alive).any(0) & WIN[i]
        frac = H.sum() / max(WIN.sum(), 1)
        if 0.08 < frac < 0.4:
            base = WIN & ~binary_erosion(~H, np.ones((5, 9)), border_value=1)  # 별 경로에서 떨어진 기본 WIN
            eb = binary_erosion(WIN & ~H, np.ones((7, 13)), border_value=0).sum()
            es = binary_erosion(H, np.ones((3, 5)), border_value=0).sum()
            best.append((eb, es, round(frac, 2), int(H.sum()), sx, sy))
best.sort(reverse=True)
for b in best[:25]: print(b)
