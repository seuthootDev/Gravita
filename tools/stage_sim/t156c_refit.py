# T156c: 후보 하나의 Goal을 다시 고름(st_G, GPN 낮게) → st_nd → 거대 플레어 다시 놓기(st_fl). 자리는 그대로.
# python t156c_refit.py <in.json> <idx> <seed> <secs> <out.json>   (GPN·FLN 환경 변수)
import sys, json, time, copy, numpy as np, t156c_g as G
src, idx, seed, secs, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]; t0 = time.time()
o, l, S = json.load(open(src))[idx]; r = np.random.default_rng(seed); R = []
l0 = copy.deepcopy(l); l0['planets'][G.FM]['p'] = (-5000.0, -5000.0)
q, T = G.xy(l0, S); kw = next((k for k in range(1, len(T)) if np.hypot(*(T[k, :2] - T[k-1, :2])) > 60), None)
print('base no-flare res', q['res'][0], 'warped', q['warped'][0], 'kw', kw, flush=True)
while time.time() - t0 < secs and kw:
    c = dict(l=copy.deepcopy(l0), S=list(S), kw=kw); c = G.st_G(r, c)
    if not c: continue
    c = G.st_nd(r, c)
    if not c: continue
    c = G.st_fl(r, c)
    if not c: continue
    s, m = G.ev(c['l']); R.append((dict(m, s=s, fl=c['fl'], gs=c['gs'], gt=c.get('gt')), c['l'], c['S'])); print(round(time.time() - t0), round(s, 4), m, c['S'], c['gs'], c.get('gt'), c['fl'], flush=True)
R.sort(key=lambda x: -x[0]['s']); json.dump(R[:6], open(out, 'w')); print('done', len(R), dict(G.FAIL))
