# python t132j_finloc.py <in> <idx> <out> <secs> <seed>
import sys, json, time, copy, numpy as np, t132j_fin as F
src, idx, out, secs, seed = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4]), int(sys.argv[5])
l = json.load(open(src))[idx][1]; r = np.random.default_rng(seed); t0 = time.time()
def sc(l):
    ok, f = F.score(l); return ok + 0.15*min(1, f/200), ok, f
def jit(l):
    q = copy.deepcopy(l); k = r.integers(6); s = r.uniform(.3, 1)
    if k == 0: q['bh'][1] = tuple(np.array(q['bh'][1]) + r.normal(0, 15*s, 2))
    elif k == 1: w = q['wind'][0]; w['p'] = tuple(np.array(w['p']) + r.normal(0, 20*s, 2)); w['ang'] += r.normal(0, 6*s)
    elif k == 2: w = q['wind'][0]; w['size'] = (max(120, w['size'][0] + r.normal(0, 30*s)), max(60, w['size'][1] + r.normal(0, 15*s))); w['acc'] = float(np.clip(w['acc'] + r.normal(0, 40*s), 120, 500))
    elif k == 3: w = q['worm'][0]; w['p'] = tuple(np.array(w['p']) + r.normal(0, 20*s, 2)); w['r'] = float(np.clip(w.get('r', 22) + r.normal(0, 6*s), 22, 45))
    elif k == 4: q['G'] = tuple(np.array(q['G']) + r.normal(0, 20*s, 2))
    else: q['worm'][1]['p'] = tuple(np.array(q['worm'][1]['p']) + r.normal(0, 25*s, 2)); q['G'] = tuple(np.array(q['G']) + r.normal(0, 25*s, 2))
    return q
b = sc(l); best = (b, l); print('start', b, flush=True)
while time.time() - t0 < secs:
    q = jit(best[1]); s = sc(q)
    if s[0] > best[0][0]:
        if np.hypot(*(np.array(q['worm'][0]['p']) - np.array(q['bh'][1]))) < 110: continue
        import t132j_fin2 as F2; bp, idle, w = F2.bypass(q)
        if bp or idle: continue
        best = (s, q); print(round(time.time() - t0), s, flush=True); json.dump([({'ok': s[1], 'frames': s[2]}, q)], open(out, 'w'), default=float)
json.dump([({'ok': best[0][1], 'frames': best[0][2]}, best[1])], open(out, 'w'), default=float); print('done', best[0])
