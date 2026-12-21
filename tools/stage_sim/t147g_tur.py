# T147g 봉인 포대 자리: 이긴 길을 마주 쏘는 자리(밀기 3 앞뒤) 무작위 → 창·막는 양. python t147g_tur.py <in.json> <수> <초> <out.json>
import sys, json, time, math, copy, numpy as np, t147g_g as g, t147g_g2 as g2
if __name__ == '__main__':
    pool = json.load(open(sys.argv[1]))[:int(sys.argv[2])]; secs = float(sys.argv[3]); r = np.random.default_rng(1); out = []
    for o, l, S in pool:
        t0 = time.time(); X = g2.smp(l, S, 5400); w0 = g.res(g.off(l, 'turret'), X) == 1; V = g.wins(X, w0); n0 = len(V); Tr = []
        for v in V[r.permutation(n0)[:40]]:
            q, T = g.xy(g.off(l, 'turret'), v.tolist()); a = int(q['exit_f'][0]); 
            if a > 0: Tr.append((T, a, a + 1 + int(v[5]) + int(v[6])))
        B = []; tried = 0
        while time.time() - t0 < secs:
            T, a, b = Tr[r.integers(len(Tr))]; i = min(int(r.uniform(a - 40, b)), len(T)-2); h = math.degrees(math.atan2(T[i, 3], T[i, 2])) + r.uniform(-24, 24)
            tp = T[i, :2] + g.u(h)*r.uniform(110, 480) + r.uniform(-10, 10, 2); per = int(r.choice([100, 150, 180])); mx = (per - 31)/60*260 + 18
            l2 = copy.deepcopy(l); l2['turret'] = [dict(p=g.rd(tp), kind='shell', aim=round((h + 180) % 360, 1), reach=round(min(mx - 2, np.hypot(*(tp - T[i, :2])) + r.uniform(20, 160))), period=per, phase=round(r.uniform(0, per/60), 2))]
            if min(np.hypot(*(t_[0][::3, :2] - tp).T).min() for t_ in Tr) < 52 or not g.ok(l2): continue
            tried += 1; w = g.res(l2, X) == 1; new = float((w0 & ~w).sum()/max(w.sum(), 1)); L = float(w.any(1).mean()); v = min(1, new/.4)*min(1, L/.17); B.append((v, round(new, 2), round(L, 3), int(w.sum()), l2))
        B.sort(key=lambda b: -b[0]); print('base', n0, round(float(w0.any(1).mean()), 3), 'tried', tried, [b[:4] + (b[4]['turret'][0]['p'], b[4]['turret'][0]['aim'], b[4]['turret'][0]['period']) for b in B[:4]], flush=True)
        out += [({}, b[4], S) for b in B[:2]]
    json.dump(out, open(sys.argv[4], 'w'))
