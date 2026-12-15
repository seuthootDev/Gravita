# 무작위 배치 생성기: 한 번 밀기 WIN 0 · 정거장 없으면 거의 실패 · 진짜 2밀기 WIN 많음
import numpy as np, t132e_s as Q, t132e_lay as T, sys, time, json
seed = int(sys.argv[1]); n = int(sys.argv[2]); rng = np.random.default_rng(seed)
A1 = range(90, 260, 8); N1 = range(4, 34, 3); A2 = range(10, 300, 10); N2 = range(4, 30, 3)
t = time.time(); best = []
for i in range(n):
    P = dict(PM=dict(p=(float(rng.uniform(560, 720)), float(rng.uniform(300, 420))), cls=1),
             CH=(float(rng.uniform(780, 1000)), float(rng.uniform(200, 520))),
             FIRE=dict(p=(float(rng.uniform(940, 1180)), float(rng.uniform(200, 460))), cls=int(rng.integers(1, 3)), ab='fire'),
             G=(float(rng.uniform(1250, 1620)), float(rng.uniform(120, 640))), FUEL=float(rng.choice([0.35, 0.45, 0.55])))
    def mk(ch=True):
        l = T.lay(P, fin=False, finale=False, refl=False, ch=ch, GR=50.0); return l
    lay = mk()
    r1 = Q.grid([60], A1, N1, [0], [0], lay=lay, two=False)[0]
    w1 = int((r1[5]['res'] == 1).sum())
    if w1: continue
    r = Q.grid([60], A1, N1, A2, N2, lay=lay)[0]; w = r[5]['res'] == 1
    if w.sum() < 100: continue
    rc = Q.grid([60], A1, N1, A2, N2, lay=mk(False))[0][5]
    nc = int((w & (rc['res'] == 1)).sum()); k = np.where(w)[0]
    hw = float((r[5]['peak_heat'][k] > 0.2).mean())
    if nc > 0.3*w.sum() or hw < 0.5: continue
    rec = dict(hw=hw, i=i, T2=int(w.sum()), noCH=nc, na1=len(np.unique(r[1][k])), heat=float(r[5]['peak_heat'][k].max()), fuel=float(r[5]['fuel'][k].mean()), P=P)
    print(json.dumps(rec), flush=True)
    if time.time() - t > 270: break
print('done', i, time.time() - t)
