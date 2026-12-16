# T132j 지역 탐색 2 (t132j_s2 점수): python t132j_loc2.py <in> <idx> <out> <secs> <seed>
import sys, json, time, numpy as np, t132j_s2 as S, t132j_loc as LC
src, idx, out, secs, seed = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4]), int(sys.argv[5])
l = json.load(open(src))[idx][1]; r = np.random.default_rng(seed); t0 = time.time(); LL = np.arange(90, 260, 3)
s = S.score(l, LL); print('start', s, flush=True); best = (s, l)
while time.time() - t0 < secs:
    q = LC.jit(r, best[1]); s2 = S.score(q, LL)
    if s2 and s2['score'] > best[0]['score']:
        best = (s2, q); print(round(time.time() - t0), s2, flush=True); json.dump([best], open(out, 'w'), default=float)
json.dump([best], open(out, 'w'), default=float); print('done', best[0])
