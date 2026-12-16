# T132j 피날레 무대: 진입(왼쪽으로) → 블랙홀 U자 → 바람 띠(오른쪽) → 웜홀 → Goal. python t132j_fin.py <seed> <secs>
import sys, json, time, copy, numpy as np, sim33
from t132j_lay import U, dv, inside
l0 = json.load(open('t132j_c2.json'))[0][1]; ent = np.load('_t132j_ent.npy'); G0 = np.array(l0['G'])
def run1(l, e, trace=False, maxf=1500):
    m = copy.deepcopy(l); m['ship'] = (float(e[1]), float(e[2])); m['v0'] = (float(e[3]), float(e[4])); L = int(e[0])
    return sim33.run(m, [L], [L], L=L, maxf=L + maxf, trace=trace)
def tr(q): return np.array([[t[0][0], t[1][0]] for t in q['tr']])
def gen(r):
    l = copy.deepcopy(l0); l['fin'] = dict(p=tuple(G0), r=60.0); l['G'] = (5000.0, 5000.0)
    e = ent[r.integers(len(ent))]; v = e[3:5]/np.hypot(*e[3:5]); n = np.array([-v[1], v[0]])
    B = e[1:3] + v*U(r, 200, 420) + n*U(r, -170, -40)     # n = 아래쪽(왼쪽으로 갈 때 n = (−vy, vx) → 아래), 음수 = 위?  둘 다 허용
    if r.random() < 0.5: B = e[1:3] + v*U(r, 200, 420) + n*U(r, 40, 170)
    if not inside(B, 60) or np.hypot(*(B - np.array(l['bh'][0]))) < 300 or B[1] < 500: return None
    l['bh'] = [l['bh'][0], tuple(map(float, B))]
    q = run1(l, e, True); xy = tr(q)
    if len(xy) < 60: return None
    vv = np.diff(xy, axis=0); h = np.degrees(np.arctan2(vv[:, 1], vv[:, 0])); h0 = h[0]
    turned = [k for k in range(len(h)) if abs((h[k] - h0 + 180) % 360 - 180) > 50 and inside(xy[k], 60)]
    if not turned: return None
    k = turned[min(len(turned) - 1, int(r.integers(5, 40)))]; P = xy[k]; d = vv[k]/np.hypot(*vv[k])
    ang = float(np.degrees(np.arctan2(d[1], d[0]))) + U(r, -20, 20); C = P + dv(ang)*U(r, 60, 160)
    l['wind'] = [dict(p=tuple(map(float, C)), size=(round(U(r, 220, 420)), round(U(r, 90, 160))), ang=round(ang, 2), acc=round(U(r, 200, 400)))]
    q = run1(l, e, True); xy = tr(q); k2 = [j for j in range(k + 60, len(xy)) if inside(xy[j], 60) and np.hypot(*(xy[j] - C)) > 120 and xy[j][1] > 580 and np.hypot(*(xy[j] - np.array(l['bh'][0]))) > 280]
    if not k2: return None
    W1 = xy[k2[int(r.integers(min(len(k2), 50)))]]
    W2 = np.array([U(r, 1300, 1850), U(r, 80, 650)]); dout = (xy[-1] - xy[-2]); 
    l["worm"] = [dict(p=tuple(map(float, W1)), partner=1, off=(0.0, 0.0), r=round(U(r, 30, 60), 1)), dict(p=tuple(map(float, W2)), partner=0, off=(0.0, 0.0))]
    q = run1(l, e, True); xy = tr(q); jw = np.where(np.hypot(*np.diff(xy, axis=0).T) > 60)[0]
    if not len(jw): return None
    j = int(jw[0]) + 1 + int(r.integers(15, 45))
    if j >= len(xy) or not inside(xy[j], 50): return None
    l['G'] = (float(xy[j][0]), float(xy[j][1])); return l
def score(l):
    ok = 0; fr = []
    for e in ent:
        q = run1(l, e); ok += int(q['res'][0] == 1); fr.append(int(q['fr'][0]) - int(e[0]))
    return ok/len(ent), float(np.median(fr))
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; n = 0
    while time.time() - t0 < secs:
        l = gen(r)
        if not l: continue
        n += 1; s, f = score(l)
        if s > 0.6:
            import t132j_fin2 as F2; bp, idle, w = F2.bypass(l)
            if bp or idle: print('bypass', bp, idle); continue
            print(round(s, 3), f, l['bh'][1], l['wind'], l['worm'][0]['p'], l['worm'][1]['p'], l['G'], flush=True)
            best.append(({'ok': s, 'frames': f}, l)); best.sort(key=lambda o: -o[0]['ok']); json.dump(best[:10], open(f't132j_fin_{seed}.json', 'w'), default=float)
    print('tries', n, 'kept', len(best), round(time.time() - t0))
