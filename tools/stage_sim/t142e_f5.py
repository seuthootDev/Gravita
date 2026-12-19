# T142e Stage 115 피날레 탐색 2(손 배치 길 끝·반사판 + 행성·Goal 무작위): t142e_f4.run 재사용. python t142e_f5.py <seed> <secs> → t142e_f5_<seed>.json
import sys, json, time, math, numpy as np, t142e_f4 as f
E = (1300.0, 560.0); TH = math.radians(45)
def refl(): return dict(p=(1385.0, 645.0), ang=-0.044, len=120.0)
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; FL = {}
    R = refl(); q = f.run(E, TH, R, dict(p=(-9999, -9999), cls=0), trace=True)
    T0 = np.array([[t[0][0], t[1][0]] for t in q[8]['tr']]); kb = int(q[8]['bounce_f'][0]); print('bounce', [int(x['bounce_f'][0]) for x in q], T0[kb].round(1), (T0[kb+10]-T0[kb]).round(1))
    while time.time() - t0 < secs:
        k = int(r.integers(kb + 40, min(len(T0) - 2, kb + 200))); dv = T0[k + 1] - T0[k - 1]; dv /= np.hypot(*dv)
        cls = int(r.integers(0, 2)); sd = 1 if r.random() < .5 else -1; Pp = T0[k] + np.array([-dv[1], dv[0]])*sd*r.uniform(70, 190)
        if not (1250 < Pp[0] < 1720 and 80 < Pp[1] < 676): continue
        if min(np.hypot(*(T0[:kb + 5] - Pp).T)) < (200 if cls == 0 else 240) + 10: FL['pre'] = FL.get('pre', 0) + 1; continue  # 반사판 전 길은 영향권 밖
        P = dict(p=(round(float(Pp[0]), 1), round(float(Pp[1]), 1)), cls=cls)
        q = f.run(E, TH, R, P, trace=True)[3]; T = np.array([[t[0][0], t[1][0]] for t in q['tr']])
        kc = int(np.argmin(np.hypot(*(T - Pp).T)))
        ks = [g for g in range(kc + 30, len(T), 3) if 1300 < T[g][0] < 1730 and 70 < T[g][1] < 686 and np.hypot(*(T[g] - Pp)) > 110]
        if not ks: FL['nog'] = FL.get('nog', 0) + 1; continue
        g = ks[r.integers(len(ks))]; G = T[g]; d1 = T[kb + 20] - T[kb]; d2 = T[g] - T[g - 3]
        turn = abs(math.degrees(math.atan2(d1[0]*d2[1] - d1[1]*d2[0], d1 @ d2)))
        if turn < 60: FL['turn'] = FL.get('turn', 0) + 1; continue
        rs = f.run(E, TH, R, P, G)
        if not all(x['res'][0] == 1 for x in rs): FL['nw'] = FL.get('nw', 0) + 1; continue
        off = int(sum(x['res'][0] == 1 for x in f.run(E, TH, R, P, G, refoff=True)))
        o = dict(P=P, G=[round(float(G[0]), 1), round(float(G[1]), 1)], turn=round(turn), off=off, fr=[int(x['fr'][0]) for x in rs])
        print(o, flush=True); best.append(o); best.sort(key=lambda z: (z['off'], -z['turn'])); json.dump(best, open(f't142e_f5_{seed}.json', 'w'))
    print(FL, 'n', len(best), 'sec', round(time.time() - t0))
