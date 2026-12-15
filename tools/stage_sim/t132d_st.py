# T132d 폭풍 탐색: 행성 M 둘레 공전 폭풍(r 40) 무작위 → 본 맵 2 격자(L2 세 값) WIN·꾹 WIN 0·본 맵 1 L 창 유지.
import sys, time, json, numpy as np, sim33 as S, t132d_lay as Y, t132d as T
F = int(sys.argv[3]) if len(sys.argv) > 3 else 48
def score(st, Ls=(20, 53, 86)):
    Y.STORM = st; Y.FUEL = F/60
    tot = 0; hold = 0; ub = 0
    for L in Ls:
        w, As, Ns, r = T.tab2(Y.main2(1), L=L, As=range(200, 381, 3), maxf=1200)
        tot += w.sum(); hold += w[:, -1].sum()
        ub += sum(1 for i in range(len(As)) if w[i].any() and not w[i, -1])
    l1 = Y.main1(room=False)
    m1 = sum(S.run(l1, [L], [L], L=L, maxf=700)['res'][0] == 17 for L in range(0, 180, 4))
    return int(tot), int(hold), ub, int(m1)
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); t0 = time.time(); k = 0
    print('ref', score(None), flush=True)
    while time.time() - t0 < float(sys.argv[2]):
        c = Y.PM if rng.random() < 0.6 else (float(rng.uniform(600, 1050)), float(rng.uniform(250, 600)))
        st = dict(orbit=(float(c[0]), float(c[1]), float(rng.uniform(60, 230)), float(rng.choice([-1, 1])*rng.uniform(0.25, 1.3)), float(rng.uniform(0, 6.283))), r=40.0)
        s = score(st); k += 1
        if s[0] >= 60 and s[1] <= 2 and s[3] >= 20:
            print('HIT', s, json.dumps(st), flush=True)
    print('tried', k)
