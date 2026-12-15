# 무작위 배치: 이긴 길이 정거장·반사판·화염 열을 모두 거침(건너뛴 WIN ≈ 0), 2밀기 WIN 많음
import numpy as np, t132e_s as Q, t132e_lay as T, sys, time, json
seed = int(sys.argv[1]); rng = np.random.default_rng(seed)
A1 = range(90, 260, 6); N1 = range(4, 34, 3); A2 = range(10, 300, 10); N2 = range(3, 27, 3)
t = time.time(); i = 0; C = [0]*4
while time.time() - t < 270:
    i += 1
    P = dict(PM=dict(p=(float(rng.uniform(580, 700)), float(rng.uniform(300, 420))), cls=1),
             CH=(float(rng.uniform(800, 1000)), float(rng.uniform(250, 500))),
             FIRE=dict(p=(float(rng.uniform(980, 1180)), float(rng.uniform(220, 460))), cls=int(rng.integers(1, 3)), ab='fire'),
             REFL=dict(p=(float(rng.uniform(1250, 1600)), float(rng.uniform(450, 720))), ang=float(rng.uniform(-0.6, 0.6)), len=140.0),
             G=(float(rng.uniform(1350, 1650)), float(rng.uniform(120, 560))), FUEL=float(rng.choice([0.35, 0.4, 0.45, 0.5, 0.6])))
    lay = T.lay(P, fin=False, finale=False, GR=50.0)
    r = Q.grid([60], A1, N1, A2, N2, lay=lay)[0]; R = r[5]; w = R['res'] == 1
    if w.sum() < 300: continue
    C[0] += 1
    skip = w & ((R['charge_f'] < 0) | (R['bounces'] == 0))
    if skip.sum() > 0.02*w.sum(): continue
    C[1] += 1
    k = np.where(w)[0]; hw = float((R['peak_heat'][k] > 0.3).mean())
    r1 = Q.grid([60], A1, range(2, 40, 1), [0], [0], lay=lay, two=False)[0][5]
    print(json.dumps(dict(i=i, W2=int(w.sum()), skip=int(skip.sum()), W1=int((r1['res'] == 1).sum()), hw=round(hw, 2), fuel=round(float(np.median(R['fuel'][k])), 2), a1=sorted(set(map(int, r[1][k]))), P=P)), flush=True)
print('done', i, C)
