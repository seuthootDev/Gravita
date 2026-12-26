# T158c 둘째 바퀴: 층 2가 선 후보(t158c_l2q_*.json)에 블랙홀 A(ha_scan) -> tune12 -> 고운 격자 확인. python _t158c_ha2.py <files...> -> t158c_q_ha.json
import sys, json, time, copy, os, numpy as np, t158c_g as g, t158c_g2 as g2
r = np.random.default_rng(0); out = []; t0 = time.time()
for fn in sys.argv[1:]:
    for l in json.load(open(fn)):
        if time.time() - t0 > 270: break
        l = {k: v for k, v in l.items() if k != '_w2'}; ha = g2.ha_scan(l)
        if not ha: print(fn, 'ha fail', flush=True); continue
        tb = g2.tune12(r, ha[0])
        if not tb: print(fn, 'tune x'); continue
        d, l2, w1, w2 = tb; G = g.grid1(l2); G2 = g.grid1(l2, 2); f1, f2 = g.window(G), g.window(G2)
        print(fn, 'tuned', round(w1, 3), round(w2, 3), 'fine', round(f1, 3), round(f2, 3), flush=True)
        if .15 <= f1 <= .22 and .15 <= f2 <= .22:
            l2['_i'] = dict(w1=round(f1, 3), w2=round(f2, 3), inv1=g.inv1(l2, G), band1=g.bands1(l2, G), band2=g.bands1(l2, G2)); out.append(l2); print('OK', l2['_i'], flush=True)
            json.dump(out, open('t158c_q_ha.json', 'w'), indent=0)
print(g.FAIL)
