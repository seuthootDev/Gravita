# T156c: 후보 하나의 박자(거대 플레어·봉인탄·역중력건·TGF 위상, 원반 위상, 웜홀 ph)를 한 축씩 훑어 ev 점수가 오르는 값으로(좌표 하강).
# python t156c_tune.py <in.json> <idx> <secs> <out.json>
import sys, json, time, copy, numpy as np, t156c_g as G
src, idx, secs, out = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; t0 = time.time()
o, l, S = json.load(open(src))[idx]; best, m = G.ev(l); print('start', round(best, 4), m, flush=True)
AX = [('planets', G.FM, 'phase', [x/60 for x in range(0, 900, 6)]), ('turret', G.BU, 'phase', [x/60 for x in range(0, 240, 2)]),
      ('turret', G.GN, 'phase', [x/60 for x in range(0, 240, 2)]), ('planets', G.TG, 'phase', [x/60 for x in range(0, 240, 2)]),
      ('smbh', 0, 'phase', list(range(0, 360, 3))), ('worm', 0, 'ph', list(range(0, 240, 2)))]
sweep = 0
while time.time() - t0 < secs:
    sweep += 1; imp = False
    for a, i, k, vals in AX:
        for v in vals:
            if time.time() - t0 > secs: break
            l2 = copy.deepcopy(l); l2[a][i][k] = round(v, 4) if k != 'ph' else int(v)
            s2, m2 = G.ev(l2)
            if s2 > best * 1.0001: best, l, m, imp = s2, l2, m2, True; print(round(time.time() - t0), a, i, k, v, round(best, 4), m2, flush=True)
    if not imp: break
json.dump([(dict(m, s=best), l, S)], open(out, 'w')); print('done sweeps', sweep, round(best, 4), m)
