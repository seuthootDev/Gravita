# T142d 본 맵 2 자이언트 제트 둘: 길 곁에서 빔이 길을 가로지르게. python t142d_jet.py <in.json> <out.json> <secs> <seed>
import sys, json, time, math, copy, numpy as np, sim36, t142d_g2 as g, t142d_loc as q
PATH = [(418, 511), (544, 461), (634, 409), (701, 363), (778, 321), (885, 288)]
def U(r, a, b): return float(r.uniform(a, b))
def jet(r):
    px, py = PATH[int(r.integers(len(PATH)))]; cls = int(r.choice([0, 1])); gr = (200, 240)[cls]
    ang = U(r, 0, 2*math.pi); d = U(r, 110, gr - 30); x = px + math.cos(ang)*d; y = py + math.sin(ang)*d
    dr = math.degrees(math.atan2(py - y, px - x)) + U(r, -20, 20)
    return dict(p=(round(x, 1), round(y, 1)), cls=cls, ab='giant', dir=round(dr, 2), phase=round(U(r, 0, 4), 3))
if __name__ == '__main__':
    c0 = json.load(open(sys.argv[1])); out = sys.argv[2]; secs = float(sys.argv[3]); r = np.random.default_rng(int(sys.argv[4]))
    base = q.score(c0); print('base', base, flush=True); t0 = time.time(); best = None
    while time.time() - t0 < secs:
        c = copy.deepcopy(c0); c['jets'] = [jet(r), jet(r)]
        if any(not (40 < j['p'][0] < 1400 and 40 < j['p'][1] < 716) for j in c['jets']): continue
        if math.dist(c['jets'][0]['p'], c['jets'][1]['p']) < 130 or any(math.dist(j['p'], c['sm']) < 260 for j in c['jets']): continue
        s = q.score(c)
        if s[0] < 0.25*base[0] or s[1] > 0.85*base[1]: continue
        if best is not None and s[0] <= best[0]: continue
        if not q.ok(c): continue
        best = s; json.dump(c, open(out, 'w')); print(best, c['jets'], flush=True)
