# T152a 위상만 훑기(혜성 ph·방향, 레이저 ph, 연사 ph): 길은 그대로 두고 "셋째 발 뒤에 건넘" 비율·창을 맞춤. python t152a_ph.py <in.json> <번호> <out.json> [secs]
import sys, json, copy, time, numpy as np, t152a_g as g, t152a_fine as f
o, l0, S = json.load(open(sys.argv[1]))[int(sys.argv[2])]; X = f.Xw(l0, 5, 1000, 6); r = np.random.default_rng(1); t0 = time.time(); R = []; secs = float(sys.argv[4]) if len(sys.argv) > 4 else 60
while time.time() - t0 < secs:
    l = copy.deepcopy(l0); l['cs']['ph'] = round((l['cs']['ph'] + r.normal(0, .5)) % 4, 2); l['turret'][0]['phase'] = round((l['turret'][0]['phase'] + r.normal(0, .5)) % 4, 2); l['turret'][1]['phase'] = round((l['turret'][1]['phase'] + r.normal(0, .4)) % 4, 2)
    w = f.W_(l, X); n = w.sum(); Lw = w.any(1).mean()
    if n < 20 or not .12 <= Lw <= .33: continue
    age, fr = f.cross_age(l, g.wins(X, w)); aft = float(((age >= 160) | (age < 60)).mean()); late = float(((age >= 160) & (age < 215)).mean())
    v = f.W_(g.off(l, ('turret', 1)), X); ch = float((v ^ w).sum()/n); la = f.W_(g.rm(l, ('turret', 0)), X); cl = float((la ^ w).sum()/n)
    R.append((round(aft + .5*late + .3*min(1, ch/.5) + .3*min(1, cl/.4) - 2*abs(Lw - .23), 3), round(float(Lw), 2), round(aft, 2), round(late, 2), round(ch, 2), round(cl, 2), round(float(v.any(1).mean()), 2), int(n), l))
R.sort(key=lambda x: -x[0]); print(len(R)); [print(x[:8], x[8]['cs']['ph'], x[8]['cs']['up'], [t['phase'] for t in x[8]['turret']]) for x in R[:8]]
P = [(g.score(x[8], S), x[8], S) for x in R[:6]]; P = [(o, l, o.get('sol', S)) for o, l, S in P]; P.sort(key=lambda o: -o[0]['s']); json.dump(P, open(sys.argv[3], 'w')); [print(p[0], p[2]) for p in P[:4]]
