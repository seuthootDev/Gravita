# T132j 피날레 4(스펙 순서): 블랙홀 휨 → 웜홀 입구(r ≤ 45, 블랙홀과 90+) → 출구 → 출구 앞 바람 띠 → Goal.  python t132j_fin4.py <seed> <secs>
import sys, json, time, copy, numpy as np, t132j_fin as F, t132j_fin2 as F2, t132j_fin3 as F3
from t132j_lay import U, dv, inside
l0 = F.l0; ent = F.ent; G0 = F.G0
def gen(r):
    l = copy.deepcopy(l0); l['fin'] = dict(p=tuple(G0), r=60.0); l['G'] = (5000.0, 5000.0)
    e = ent[r.integers(len(ent))]; vv = e[3:5]/np.hypot(*e[3:5]); n = np.array([-vv[1], vv[0]])
    B = e[1:3] + vv*U(r, 150, 450) + n*r.choice([-1, 1])*U(r, 50, 200)
    if not inside(B, 60) or np.hypot(*(B - np.array(l['bh'][0]))) < 300 or B[1] < 480: return None
    l['bh'] = [l['bh'][0], tuple(map(float, B))]
    q = F.run1(l, e, True); xy = F.tr(q)
    k2 = [j for j in range(10, min(len(xy), 200)) if inside(xy[j], 60) and 90 < np.hypot(*(xy[j] - B)) < 260 and np.hypot(*(xy[j] - np.array(l['bh'][0]))) > 260 and np.hypot(*(xy[j] - G0)) > 110]
    if not k2: return None
    W1 = xy[k2[int(r.integers(len(k2)))]]; W2 = np.array([U(r, 1250, 1850), U(r, 80, 660)])
    l['worm'] = [dict(p=tuple(map(float, W1)), partner=1, off=(0.0, 0.0), r=round(U(r, 30, 45), 1)), dict(p=tuple(map(float, W2)), partner=0, off=(0.0, 0.0))]
    q = F.run1(l, e, True); xy = F.tr(q); jw = np.where(np.hypot(*np.diff(xy, axis=0).T) > 60)[0]
    if not len(jw): return None
    j0 = int(jw[0]) + 1; d = xy[min(len(xy) - 1, j0 + 3)] - xy[j0]
    if np.hypot(*d) < 1: return None
    d /= np.hypot(*d); hd = float(np.degrees(np.arctan2(d[1], d[0])))
    ang = hd + r.choice([-1, 1])*U(r, 40, 110); sz = (round(U(r, 200, 400)), round(U(r, 90, 160)))
    C = W2 + d*U(r, 60, 140); ok, u, v = F3.rect_in(C, sz, ang)
    if not ok: return None
    l['wind'] = [dict(p=tuple(map(float, C)), size=sz, ang=round(ang, 2), acc=round(U(r, 220, 420)))]
    q = F.run1(l, e, True); xy = F.tr(q); ins = [j for j in range(j0, len(xy)) if F3.in_rect(xy[j], C, u, v, sz)]
    if len(ins) < 8: return None
    ks = [j for j in range(ins[-1] + 10, min(len(xy), ins[-1] + 70)) if inside(xy[j], 50)]
    if not ks: return None
    G = xy[ks[int(r.integers(len(ks)))]]; l['G'] = (float(G[0]), float(G[1])); return l
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; n = 0; sub = ent[::6]
    while time.time() - t0 < secs:
        l = gen(r)
        if not l: continue
        n += 1; s = sum(int(F.run1(l, e)['res'][0] == 1) for e in sub)/len(sub)
        if s < 0.45: continue
        s, f, s2 = F3.full(l)
        if s - s2 < 0.3: continue
        bp, idle, w = F2.bypass(l); print(round(s, 3), 'nowind', round(s2, 3), f, 'bypass', bp, idle, flush=True)
        if bp == 0 and idle == 0:
            best.append(({'ok': s, 'frames': f, 'nowind': s2}, l)); best.sort(key=lambda o: -o[0]['ok']); json.dump(best[:10], open(f't132j_fin4_{seed}.json', 'w'), default=float)
    print('tries', n, 'kept', len(best), round(time.time() - t0))
