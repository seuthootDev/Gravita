# T127c 구조 캡슐 자리(선택): 기본·별 해법은 안 닿고(끄는 것 없이 그대로 WIN), 이기는 길 일부가 끌고 Goal(resc). 본 맵 1 길(방치·해법)도 안 닿게.
import numpy as np, sim32, t127c_lay as Y
As = np.arange(150, 236, 3); Ns = np.arange(1, 37)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
L = Y.LAUNCH; rng = np.random.default_rng(83); res = []
for it in range(1500):
    p = (float(np.round(rng.uniform(560, 1080), 1)), float(np.round(rng.uniform(80, 580), 1)))
    if min(np.hypot(p[0]-q[0], p[1]-q[1]) for q in (Y.G, Y.PM, Y.STAR, Y.OH, Y.PS['p'])) < 70: continue
    cap = [dict(p=p, ang=float(np.round(rng.uniform(-180, 180), 1)), speed=12.0, len=float(rng.choice([80.0, 120.0, 160.0])))]
    seg = [(p[0]+np.cos(np.radians(cap[0]['ang']))*cap[0]['len']*t, p[1]+np.sin(np.radians(cap[0]['ang']))*cap[0]['len']*t) for t in np.linspace(0, 1, 9)]
    if min(np.hypot(q[0]-c[0], q[1]-c[1]) for q in seg for c in (Y.G, Y.PM, Y.STAR)) < 80: continue
    if not all(40 < q[0] < 1112 and 40 < q[1] < 608 for q in seg): continue
    lay = dict(Y.main2(Y.ANSWER), star=Y.STAR, rescue=cap)
    o = sim32.run(lay, np.r_[Y.SOL[0], Y.STAR_SOL[0], L+AA], np.r_[Y.SOL[1], Y.STAR_SOL[1], L+AA+NN], L=L, maxf=1500)
    if (o['tow_f'][:2] >= 0).any() or not (o['res'][:2] == 1).all(): continue
    w = o['res'][2:] == 1; r = w & (o['resc'][2:] > 0)
    m1 = sim32.run(dict(Y.main1(), rescue=cap), [L, 248], [L, 287], L=L, maxf=2400)
    if (m1['tow_f'] >= 0).any(): continue
    if r.sum() >= 15: res.append((int(r.sum()), int(w.sum()), cap))
res.sort(key=lambda t: -t[0])
for t in res[:12]: print(t)
