# T156a: 반사판을 지금 해법 길 위(캐링턴 뒤)에 다시 놓고 Goal을 다시 고른다. python t156a_rf.py <in.json> <seed> <secs> → t156a_p_<seed>.json
import sys, json, math, copy, time, os, numpy as np, t156a_g as g
P = json.load(open(sys.argv[1])); r = np.random.default_rng(int(sys.argv[2])); secs = float(sys.argv[3]); t0 = time.time(); out = []
for ci, (o, l, S) in enumerate(P[:2]):
    l.pop('_info', None); S = o.get('sol', S); q, T = g.xy(l, S); k0 = S[1] + S[2] + S[3]; out.append((o, l, S))
    ks = [k for k in range(k0, len(T)-2) if 1180 < T[k, 0] < 1460 and g.inb(T[k], 60)]
    while ks and time.time() - t0 < secs*(ci + 1)/2:
        k = int(r.choice(ks)); h = math.atan2(T[k, 3], T[k, 2]); a = h + math.pi/2 + float(r.choice([-1, 1]))*math.radians(r.uniform(20, 65))
        l2 = copy.deepcopy(l); l2['refl'] = [dict(p=g.rd(T[k, :2]), ang=round(a, 3), len=round(r.uniform(90, 150)), boost=True)]; l2.pop('G', None)
        if not g.ok(l2): continue
        q2 = g.go(l2, S)
        if q2['bounces'][0] < 1: continue
        v, G, _ = g.goal(l2, S)
        if v < .02: continue
        l2['G'] = G; o2 = g.score(l2, S); out.append((dict(o2, v=round(v, 2)), l2, o2.get('sol', S))); print(round(o2['s'], 5), o2.get('Lw'), o2.get('drop'), o2.get('band'), o2.get('ch', {}).get('ref-'), flush=True)
out.sort(key=lambda o: -o[0]['s']); json.dump(out[:6], open(f't156a_p_{sys.argv[2]}.json', 'w')); print(out[0][0])
