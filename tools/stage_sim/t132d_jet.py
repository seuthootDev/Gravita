# T132d 자이언트 제트 탐색(본 맵 2 띠 뒤 구간). 점수 = L2 0..180/6 WIN 합, 이기는 L2 띠, 꾹.
import sys, time, json, numpy as np, sim33 as S, t132d_lay as Y, t132d as T
def score(jet):
    Y.JET = jet; tot = 0; hold = 0; okL = []
    for L in range(0, 181, 6):
        w, As, Ns, r = T.tab2(Y.main2(1), L=L, As=range(240, 361, 3), maxf=1300)
        tot += w.sum(); hold += w[:, -1].sum(); okL.append(int(w.sum() > 3))
    return int(tot), int(hold), okL
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); t0 = time.time(); k = 0
    print('ref', score(None), flush=True)
    while time.time() - t0 < float(sys.argv[2]):
        cls = int(rng.integers(0, 2))
        if rng.random() < 0.5: p = (float(rng.uniform(850, 1120)), float(rng.uniform(420, 620))); d = -90 + rng.uniform(-45, 45)
        else: p = (float(rng.uniform(850, 1120)), float(rng.uniform(30, 150))); d = 90 + rng.uniform(-45, 45)
        if np.hypot(p[0]-Y.G[0], p[1]-Y.G[1]) < 120: continue
        jet = dict(p=p, cls=cls, dir=float(d), phase=float(rng.uniform(0, 4)))
        s = score(jet); k += 1
        n = sum(s[2])
        if s[0] >= 300 and 4 <= n <= 9:
            print('HIT', s[0], s[1], ''.join(map(str, s[2])), json.dumps(jet), flush=True)
    print('tried', k)
