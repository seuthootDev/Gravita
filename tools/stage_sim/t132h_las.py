# T132h 레이저 탐색: 본 맵 2 창 0.3~0.6, 본 맵 1 창 유지. 사용: python t132h_las.py <cfg.json> <seed> <초>
import sys, time, json, math, numpy as np, t132h_s as S
M2 = [(262, 352), (285, 346), (313, 339), (344, 331), (380, 324), (419, 317), (547, 270), (590, 252), (630, 237), (665, 220), (698, 202), (728, 183), (462, 309), (500, 290)]
c0 = json.load(open(sys.argv[1])); rng = np.random.default_rng(int(sys.argv[2])); t0 = time.time(); k = 0
w1b = S.m1(c0)[0]
while time.time() - t0 < float(sys.argv[3]):
    q = M2[int(rng.integers(len(M2)))]; la = rng.uniform(0, 2*np.pi); ld = rng.uniform(60, 200)
    lp = (q[0] - ld*math.cos(la), q[1] - ld*math.sin(la))
    if not (25 < lp[0] < 1415 and 25 < lp[1] < 731): continue
    c = dict(c0, las=dict(p=(float(lp[0]), float(lp[1])), aim=float(math.degrees(la)), reach=float(ld + rng.uniform(15, 60)), phase=float(rng.uniform(0, 5)), period=int(rng.choice([100, 150, 300]))))
    k += 1
    W = S.m2(c); fl = W.any((1, 2)).mean()
    if not (0.3 <= fl <= 0.6): continue
    w1 = S.m1(c)[0]
    print('HIT', round(float(fl), 2), round(float(w1.mean()), 2), int((w1 != w1b).sum()), int(W.sum()), json.dumps(c['las']), flush=True)
print('tried', k)
