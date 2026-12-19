# T142e 피날레 진입 원 자리 고르기: 이긴 칸 표본 궤적이 반경 R 안을 지나는 비율이 높은 격자점 + 진입에서 밀기 자르고 Goal 비율
import sys, numpy as np, sim36, t142e_g as g, t142e_lay as t, t142e_fin as f
RS = [float(x) for x in sys.argv[1:]]
l = t.base(); l.pop('fin')
ax, o = g.lattice(l, (4, 3, 2)); W = np.argwhere(o['res'] == 1); rng = np.random.default_rng(0)
W = W[rng.choice(len(W), min(300, len(W)), replace=False)]
E = [(int(ax[0][i]), int(ax[1][j]), int(ax[2][k])) for i, j, k in W]
res, fr, ff, TR = f.runall(l, E, trace=True)
for R in RS:
    xs = np.arange(1000, 1340, 20); ys = np.arange(60, 700, 20); best = []
    for x in xs:
        for y in ys:
            c = np.array([x, y]); hit = []; 
            for e, T in enumerate(TR):
                d = np.hypot(*(T - c).T); k = np.where(d < R)[0]
                if len(k): hit.append((e, k[0] + E[e][0]))
            if len(hit) < 0.6*len(E): continue
            # 진입 frame 뒤에 밀기가 남은 비율(입력 없이 굴러가야 하는 구간에 밀기가 걸침)
            late = np.mean([E[e][0] + E[e][1] + E[e][2] > kf for e, kf in hit])
            best.append((len(hit)/len(E), round(float(late), 3), x, y))
    best.sort(key=lambda b: (-b[0], b[1]))
    print(R); [print(b) for b in best[:8]]
