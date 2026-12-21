# T147i 방 국소 탐색(답의 N 폭을 넓힘): python t147i_roomopt.py <seed> <secs> <room json ...> → t147i_room_<seed>.json
import sys, json, time, copy, numpy as np, t147i_room as R
seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); N0 = 11
def val(cfg):
    b = R.score(cfg, R.table(cfg, np.arange(0, 240, 10)), N0)
    return (0, None) if not b else (min(b[5], 9)**2*min(1, b[4]/.35)*min(1, b[0]/.35), b)
P = [val(d['cfg']) + (d['cfg'],) for f in sys.argv[3:] for d in json.load(open(f))]; P.sort(key=lambda x: -x[0]); P = P[:7]; print([round(p[0], 1) for p in P]); k = 0
while time.time() - t0 < secs:
    i = int(r.integers(len(P))); c = copy.deepcopy(P[i][2]); s = float(r.choice([.3, 1, 2])); N = r.normal
    for _ in range(int(r.integers(1, 4))):
        j = int(r.integers(0, 5))
        if j == 0: c['entry'] = [float(np.clip(c['entry'][0] + N(0, 12*s), 85, 230)), float(np.clip(c['entry'][1] + N(0, 12*s), 130, 520))]
        elif j == 1: c['vel'] = [float(v + N(0, 8*s)) for v in c['vel']]
        elif j == 2: c['pc'] = [float(np.clip(c['pc'][0] + N(0, 12*s), 380, 780)), float(np.clip(c['pc'][1] + N(0, 12*s), 215, 435))]
        elif j == 3: m = c['moons'][int(r.integers(2))]; m['R'] = float(m['R'] + N(0, 5*s)); m['ph'] = float((m['ph'] + N(0, .3*s)) % 6.2832)
        else: c['moons'][1]['cls'] = int(r.integers(0, 3))
    if c['moons'][0]['R'] < 110 or c['moons'][1]['R'] - c['moons'][0]['R'] < 42 or np.hypot(*(np.array(c['entry']) - c['pc'])) < c['moons'][1]['R'] + 60: continue
    c['R'] = c['moons'][1]['R']; v = val(c); k += 1
    if v[0] > P[i][0]: P[i] = v + (c,)
P.sort(key=lambda x: -x[0]); print('it', k); json.dump([dict(cfg=c, ans=b[1], w1=b[2], w2=b[3], frac=b[4], nw=b[5], s=b[0]) for v, b, c in P if b], open(f't147i_room_{seed}.json', 'w')); [print(round(v, 1), [round(x, 2) for x in b[4:]], b[1]) for v, b, c in P if b]
