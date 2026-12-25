# T156c 마감: w1[2] 자리 그대로, 해법 SOL 기준으로 거대 플레어만 다시(st_fl, FLLW) → ev
import sys, os, json, time, copy, numpy as np, t156c_g as G
src, idx, seed, secs, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]; SOL = json.loads(sys.argv[6]); t0 = time.time()
o, l, S = json.load(open(src))[idx]; r = np.random.default_rng(seed); R = []
l0 = copy.deepcopy(l); l0['planets'][G.FM]['p'] = (-5000.0, -5000.0)
while time.time() - t0 < secs:
    c = G.st_fl(r, dict(l=copy.deepcopy(l0), S=list(SOL)))
    if not c: continue
    s, m = G.ev(c['l']); R.append((dict(m, s=s, fl=c['fl']), c['l'], SOL)); print(round(time.time() - t0), round(s, 4), c['fl'], {k: m[k] for k in ('Lw','og','foL','nw','np1','idl','bd')}, flush=True)
R.sort(key=lambda x: -x[0]['s']); json.dump(R[:6], open(out, 'w')); print('done', len(R), dict(G.FAIL))
