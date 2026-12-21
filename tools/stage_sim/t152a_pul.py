# T152a 펄서·Goal 자리만 훑어 "펄서를 돌아 드는 우회로"(밀기·급유 빼고 WIN)를 없앰. python t152a_pul.py <in> <out> <secs>
import sys, json, copy, time, numpy as np, t152a_g as g, t152a_fine as f
o, l0, S = json.load(open(sys.argv[1]))[0]; X = f.Xw(l0, 3, 700, 10); r = np.random.default_rng(4); t0 = time.time(); R = []; n_ = 0
while time.time() - t0 < float(sys.argv[3]):
    l = copy.deepcopy(l0); p = l['pulsar'][0]; p['p'] = g.rd((r.uniform(1080, 1390), r.uniform(60, 520))); p['phase'] = round(r.uniform(0, 1), 2)
    if r.random() < .6: l['G'] = g.rd(np.array(l0['G']) + r.normal(0, 30, 2))
    if not g.ok(l): continue
    n_ += 1; w = f.W_(l, X); n = int(w.sum()); Lw = float(w.any(1).mean())
    if n < 40 or not .18 <= Lw <= .36: continue
    d = [float(f.W_(l, g.z(X, i)).sum()/n) for i in (2, 4)] + [float(f.W_(l, X, charger_on=False).sum()/n)]
    if max(d) > .2: continue
    v = f.W_(g.off(l, ('pulsar', 0)), X); v0 = f.W_(g.rm(l, ('pulsar', 0)), X); ms = float((v ^ w).sum()/n); m0 = float((v0 ^ w).sum()/n); R.append((min(1, ms/.4) + .3*min(1, m0/.4) - 6*sum(d) - 2*max(0, Lw - .3), n, round(Lw, 2), [round(x, 3) for x in d], round(ms, 2), round(m0, 2), l))
R.sort(key=lambda x: -x[0]); print(n_, len(R)); [print([round(x[0], 2)] + list(x[1:6]), x[6]['pulsar'][0]['p'], x[6]['pulsar'][0]['phase'], x[6]['G']) for x in R[:8]]
P = [(g.score(x[6], S), x[6], S) for x in R[:5]]; P = [(o, l, o.get('sol', S)) for o, l, S in P]; P.sort(key=lambda o: -o[0]['s']); json.dump(P, open(sys.argv[2], 'w')); [print(p[0], p[2]) for p in P[:3]]
