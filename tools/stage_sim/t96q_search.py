# T96q: 가짜 주황 연쇄 무작위 탐색. python t96q_search.py <seed> <초>
import t96q as Q, t96h as H, sim24 as S, numpy as np, time, sys
t = time.time(); seed = int(sys.argv[1]); TL = float(sys.argv[2]); rng = np.random.default_rng(seed)
o = H.old_sets(); A, B = o['A'], o['B']
ak, _ = Q.amber_states(); cand = np.load('_q_cand.npy')
bp, blay = Q.blue_pts()
# 진짜 피날레 비행 구간 점(출구+off → 다음 입구) — 새 블랙홀이 300 밖
seg = []
pairs = [(bp[i], bp[i+1]) for i in range(0, 10, 2)]
for i in range(5):
    a = np.array(pairs[i][1]) + (25, 15); b = np.array(pairs[i+1][0]) if i < 4 else np.array(blay['G'])
    for s in np.linspace(0, 1, 9): seg.append(a + s*(b-a))
seg += [np.array(p) for p in bp]
cnt = dict(geo=0, nw=0, ok=0)
while time.time()-t < TL:
    X0 = (int(rng.integers(800, 900)), int(rng.integers(380, 440)))
    Js = []; Ds = []
    for i in range(5):
        th = rng.uniform(-110, -10); L = rng.uniform(90, 180)
        Js.append((round(L*np.cos(np.radians(th))), round(L*np.sin(np.radians(th))))); Ds.append(float(rng.choice([80, 90, 100])))
    BHd = (int(rng.integers(0, 120)), int(rng.integers(60, 160)))
    lay, pr, bh = Q.build(X0, Js, Ds, BHd)
    pts = [p for p in [q for pp in pr[1:] for q in pp]] + [pr[0][1]]
    if min(p[1] for p in pts) < 380 or max(p[1] for p in pts) > 610 or max(p[0] for p in pts) > 1660 or bh[0] > 1800 or bh[1] > 612 or pts[-2][0] < 1350:
        cnt['geo'] += 1; continue
    if min(np.hypot(p[0]-q[0], p[1]-q[1]) for i, p in enumerate(pts) for q in pts[i+1:]) < 75 or \
       min(np.hypot(p[0]-q[0], p[1]-q[1]) for p in pts for q in bp) < 90 or \
       min(np.hypot(bh[0]-q[0], bh[1]-q[1]) for q in seg) < 310:
        cnt['geo'] += 1; continue
    r = S.run(lay, A[cand], B[cand], maxf=3000)
    if (r['res'] == 1).any() or (r['res'] == 0).any(): cnt['nw'] += 1; continue
    ra = S.run(lay, A[ak], B[ak], maxf=3000)
    ride = float(((ra['warped'] >= 6) & (ra['res'] == 5)).mean()); bhr = float((ra['res'] == 5).mean())
    cnt['ok'] += 1
    print('%.3f %.3f' % (ride, bhr), X0, Js, Ds, BHd, bh, '%.0fs' % (time.time()-t), flush=True)
print(cnt)
