# T156c 셋째 바퀴: 후보 하나의 자리(플레어·웜홀·Goal 빼고)는 그대로, 웜홀(st_w, WAD)부터 다시 → st_bd → st_G → st_nd → st_fl → ev.
# python t156c_rew.py <in.json> <idx> <seed> <secs> <out.json>
import sys, json, time, copy, numpy as np, t156c_g as G
src, idx, seed, secs, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]; t0 = time.time()
o, l, S = json.load(open(src))[idx]; r = np.random.default_rng(seed); R = []
l0 = copy.deepcopy(l); l0['planets'][G.FM]['p'] = (-5000.0, -5000.0); l0['worm'] = []; l0.pop('G', None)
q, T = G.xy(l0, S); xs = G.cross(T, l0['smbh'][0]['p']); ks = int(xs[-1]); print('ks', ks, 'len', len(T), flush=True)
while time.time() - t0 < secs:
    c = G.st_w(r, dict(l=copy.deepcopy(l0), S=list(S), ks=ks))
    if not c: continue
    for f in (G.st_bd, G.st_G, G.st_nd, G.st_fl):
        c = f(r, c)
        if not c: break
    if not c: continue
    s, m = G.ev(c['l']); R.append((dict(m, s=s), c['l'], c['S'])); print(round(time.time() - t0), round(s, 4), m, c['S'], flush=True)
R.sort(key=lambda x: -x[0]['s']); json.dump(R[:6], open(out, 'w')); print('done', len(R), dict(G.FAIL))
