# T132j 피날레 3: 블랙홀 휨 → 바람 띠(꼭 필요) → 웜홀(r ≤ 45, 블랙홀과 110+) → 출구 → Goal.  python t132j_fin3.py <seed> <secs>
import sys, json, time, copy, numpy as np, sim33, t132j_fin as F, t132j_fin2 as F2
from t132j_lay import U, dv, inside
l0 = F.l0; ent = F.ent; G0 = F.G0
def rect_in(C, sz, ang, m=15):
    a = np.radians(ang); u = np.array([np.cos(a), np.sin(a)]); v = np.array([-u[1], u[0]])
    return all(inside(C + u*sx*sz[0]/2 + v*sy*sz[1]/2, m) for sx in (-1, 1) for sy in (-1, 1)), u, v
def in_rect(p, C, u, v, sz): d = p - C; return abs(d @ u) < sz[0]/2 and abs(d @ v) < sz[1]/2
def gen(r):
    l = copy.deepcopy(l0); l['fin'] = dict(p=tuple(G0), r=60.0); l['G'] = (5000.0, 5000.0)
    e = ent[r.integers(len(ent))]; vv = e[3:5]/np.hypot(*e[3:5]); n = np.array([-vv[1], vv[0]])
    B = e[1:3] + vv*U(r, 150, 450) + n*r.choice([-1, 1])*U(r, 50, 200)
    if not inside(B, 60) or np.hypot(*(B - np.array(l['bh'][0]))) < 300 or B[1] < 480: return None
    l['bh'] = [l['bh'][0], tuple(map(float, B))]
    q = F.run1(l, e, True); xy = F.tr(q)
    if len(xy) < 80: return None
    k = int(r.integers(25, min(len(xy) - 30, 140))); P = xy[k]; d = xy[k + 2] - xy[k]; d /= np.hypot(*d)
    if not inside(P, 60) or np.hypot(*(P - B)) < 70: return None
    ang = float(np.degrees(np.arctan2(d[1], d[0]))) + U(r, -50, 50); sz = (round(U(r, 200, 420)), round(U(r, 80, 150)))
    C = P + dv(ang)*U(r, 0.3, 0.5)*sz[0]; ok, u, v = rect_in(C, sz, ang)
    if not ok: return None
    l['wind'] = [dict(p=tuple(map(float, C)), size=sz, ang=round(ang, 2), acc=round(U(r, 200, 420)))]
    q = F.run1(l, e, True); xy = F.tr(q); ins = [j for j in range(len(xy)) if in_rect(xy[j], C, u, v, sz)]
    if len(ins) < 10: return None
    k2 = [j for j in range(ins[-1] + 5, min(len(xy), ins[-1] + 90)) if inside(xy[j], 60) and np.hypot(*(xy[j] - B)) > 110 and np.hypot(*(xy[j] - np.array(l['bh'][0]))) > 260 and np.hypot(*(xy[j] - G0)) > 120]
    if not k2: return None
    W1 = xy[k2[int(r.integers(len(k2)))]]; W2 = np.array([U(r, 1300, 1850), U(r, 80, 650)])
    l['worm'] = [dict(p=tuple(map(float, W1)), partner=1, off=(0.0, 0.0), r=round(U(r, 26, 45), 1)), dict(p=tuple(map(float, W2)), partner=0, off=(0.0, 0.0))]
    q = F.run1(l, e, True); xy = F.tr(q); jw = np.where(np.hypot(*np.diff(xy, axis=0).T) > 60)[0]
    if not len(jw): return None
    j = int(jw[0]) + 1 + int(r.integers(20, 60))
    if j >= len(xy) or not inside(xy[j], 50): return None
    l['G'] = (float(xy[j][0]), float(xy[j][1])); return l
def full(l):
    s, f = F.score(l); m = copy.deepcopy(l); m['wind'] = []; s2, _ = F.score(m); return s, f, s2
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; n = 0; sub = ent[::6]
    while time.time() - t0 < secs:
        l = gen(r)
        if not l: continue
        n += 1; s, _ = F.score(l) if False else (sum(int(F.run1(l, e)['res'][0] == 1) for e in sub)/len(sub), 0)
        if s < 0.45: continue
        s, f, s2 = full(l)
        if s - s2 < 0.3: print('wind useless', round(s, 2), round(s2, 2)); continue
        bp, idle, w = F2.bypass(l)
        print(round(s, 3), 'nowind', round(s2, 3), f, 'bypass', bp, idle, flush=True)
        if bp == 0 and idle == 0:
            best.append(({'ok': s, 'frames': f, 'nowind': s2}, l)); best.sort(key=lambda o: -o[0]['ok']); json.dump(best[:10], open(f't132j_fin3_{seed}.json', 'w'), default=float)
    print('tries', n, 'kept', len(best), round(time.time() - t0))
