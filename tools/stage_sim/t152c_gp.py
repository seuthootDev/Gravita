# T152c 세 번째: Goal을 기본 해법 길 위(반사판 뒤) 여러 자리에 놓아 ev4(+띠)로 고름. python t152c_gp.py <in.json> <sol json> <out.json>
import sys, json, time, numpy as np, t152c_g4 as G, t152c_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; v = json.loads(sys.argv[2]); t0 = time.time(); q, T = g.xy(dict(l, G=(-999, -999)), v, 700)
rk = g.near(T, np.array(l['refl'][0]['p'])); best = (G.ev(l), l['G']); print('start', best, flush=True)
P = [l['planets'][i]['p'] for i in range(4)] + [t['p'] for t in l['turret']] + [l['refl'][0]['p']]
for k in range(max(30, rk - 120), min(len(T) - 1, rk + 260), 5):
    p = g.rd(T[k, :2])
    if not g.inb(p, 55) or min(g.dist(p, x) for x in P) < 75: continue
    l2 = dict(l, G=p); z = g.idle(g.off(l2, ('planets', 1)), 2)
    if z: print(k - rk, p, 'idle', z); continue
    e = G.ev(l2); print(k - rk, p, round(e[0], 4), e[1].get('bd'), e[1].get('Lw'), e[1].get('np2'), e[1].get('nrf'), flush=True)
    if e[0] > best[0][0]: best = (e, p)
    if time.time() - t0 > 270: break
l['G'] = best[1]; json.dump([[dict(s=best[0][0]), l, S]], open(sys.argv[3], 'w')); print('best', best)
