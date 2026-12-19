# T142e Stage 115 피날레 3안: 진입 원(퍼즐 임시 Goal 자리) → 초대질량 F를 고리(180) 밖으로 멀리 지나 새총 → Goal(고리 밖).
#  고리 틈 박자에 기대지 않음(도착 frame이 퍼져도 됨). 원본 블랙홀(F 능력 무효)이면 새총이 약해 못 닿아야 함.
# python t142e_fin3.py <seed> <idx> <secs> [rs] → t142e_fin3_<seed>_<idx>.json
import sys, os, json, time, numpy as np, sim36
import t142e_g as g, t142e_fin as f
if __name__ == '__main__':
    seed, idx, secs = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); rs = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    sc, l = json.load(open(f't142e_g_{seed}.json'))[idx]
    E = f.entries(l, n=int(os.environ.get('NE', 150)), rs=rs); r = np.random.default_rng(rs + 3); t0 = time.time(); best = []
    Gx = np.array(l['G']); smp = [np.array(h['p']) for h in l['smbh']]; FL = {}
    while time.time() - t0 < secs:
        P = np.array([r.uniform(1250, 1700), r.uniform(120, 636)])
        if np.hypot(*(P - Gx)) < 260 or any(np.hypot(*(P - s)) < 600 for s in smp): continue
        F = dict(p=(round(float(P[0]), 1), round(float(P[1]), 1)), phase=round(float(r.uniform(0, 360)), 1))
        res, fr, ff, TR = f.runall(f.full(l, F), E, trace=True)
        if (ff >= 0).mean() < 0.9: FL['ent'] = FL.get('ent', 0) + 1; continue
        # 고리 밖으로 지나며(최소 거리 200~330) 많이 꺾인 궤적
        dm = np.array([np.min(np.hypot(*(T - P).T)) if len(T) else 0 for T in TR])
        okm = (dm > 195) & (dm < 390)
        if okm.mean() < 0.6: FL['near'] = FL.get('near', 0) + 1; continue
        e0 = int(r.choice(np.where(okm)[0])); T0 = TR[e0]; d0 = np.hypot(*(T0 - P).T); k0 = int(np.argmin(d0))
        cand = [T0[k] for k in range(k0 + 10, len(T0), 6) if 70 < T0[k][0] < 1730 and 70 < T0[k][1] < 686 and d0[k] > 230]
        bg = (0, None)
        for Gp in cand[:40]:
            s = f.score_goal(TR, res, np.ones(len(E), bool), Gp)
            if s > bg[0]: bg = (s, Gp)
        if bg[1] is None or bg[0] < float(os.environ.get('PRE', 0.8)): FL['low'] = FL.get('low', 0) + 1; continue
        Gp = bg[1]
        r2, _, _, _ = f.runall(f.full(l, F, Gp), E); gl = float((r2 == 1).mean())
        rP, _, _, _ = f.runall(f.full(l, dict(F, item='ability_off'), Gp), E); pl = float((rP == 1).mean())
        rN, _, _, _ = f.runall(f.full(l, None, Gp), E); pn = float((rN == 1).mean())
        out = dict(F=F, G=[round(float(Gp[0]), 1), round(float(Gp[1]), 1)], goal=round(gl, 3), plain=round(pl, 3), none=round(pn, 3))
        print(out, flush=True); best.append(out); best.sort(key=lambda o: -(o['goal'] - max(o['plain'], o['none'])))
        json.dump(best[:20], open(f't142e_fin3_{seed}_{idx}.json', 'w'))
    print(FL, 'sec', round(time.time() - t0))
