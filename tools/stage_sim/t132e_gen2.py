# 무작위 배치(반사판 포함): 한 밀기 WIN 0 · 정거장 없이 WIN ≤ 25% · 열 ≥ 0.3 · 진짜 2밀기 WIN 많음
import numpy as np, t132e_s as Q, t132e_lay as T, sys, time, json
seed = int(sys.argv[1]); rng = np.random.default_rng(seed)
A1 = range(90, 260, 6); N1 = range(4, 34, 3); A2 = range(10, 300, 10); N2 = range(3, 27, 3)
t = time.time(); i = 0; C = [0]*5
while time.time() - t < 270:
    i += 1
    P = dict(PM=dict(p=(float(rng.uniform(580, 700)), float(rng.uniform(300, 420))), cls=1),
             CH=(float(rng.uniform(800, 1000)), float(rng.uniform(250, 500))),
             FIRE=dict(p=(float(rng.uniform(980, 1180)), float(rng.uniform(220, 460))), cls=int(rng.integers(1, 3)), ab='fire'),
             REFL=dict(p=(float(rng.uniform(1250, 1600)), float(rng.uniform(450, 720))), ang=float(rng.uniform(-0.6, 0.6)), len=140.0),
             G=(float(rng.uniform(1350, 1650)), float(rng.uniform(120, 560))), FUEL=float(rng.choice([0.35, 0.4, 0.45, 0.5])))
    mk = lambda **k: T.lay(P, fin=False, finale=False, GR=50.0, **k)
    lay = mk()
    r = Q.grid([60], A1, N1, A2, N2, lay=lay)[0]; w = r[5]['res'] == 1
    if w.sum() < 300: continue
    C[0] += 1
    k = np.where(w)[0]; hw = float((r[5]['peak_heat'][k] > 0.3).mean())
    if hw < 0.5: continue
    C[1] += 1
    r1 = Q.grid([60], A1, range(2, 40, 1), [0], [0], lay=lay, two=False)[0]
    if (r1[5]['res'] == 1).sum() > 2: continue
    C[2] += 1
    rc = Q.grid([60], A1, N1, A2, N2, lay=mk(ch=False))[0][5]; nc = int((w & (rc['res'] == 1)).sum())
    print('nc', nc, w.sum(), flush=True)
    if nc > 0.5*w.sum(): continue
    C[3] += 1
    rr = Q.grid([60], A1, N1, A2, N2, lay=mk(refl=False))[0][5]; nr = int((w & (rr['res'] == 1)).sum())
    print(json.dumps(dict(i=i, W2=int(w.sum()), noCH=nc, noREFL=nr, hw=hw, a1=sorted(set(map(int, r[1][k]))), P=P)), flush=True)
print('done', i, C)
