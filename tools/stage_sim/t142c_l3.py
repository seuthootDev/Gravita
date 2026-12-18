# T142c 셋째 레이저 찾기: 출발 길(x 150~420)을 가로지르는 레이저 하나를 더해 창 0.25~0.38, 좋은 칸 많은 것.
# python t142c_l3.py <json> <seed> <secs> → t142c_l3_<seed>.json
import sys, os, json, time, copy, math, numpy as np, t142c_g as S
l0 = json.load(open(sys.argv[1])); r = np.random.default_rng(int(sys.argv[2])); t0 = time.time(); best = None
q, xy = S.tr(l0, 0, 0, 0, maxf=200); ks = [k for k in range(len(xy)) if 150 < xy[k][0] < 420]
while time.time() - t0 < float(sys.argv[3]):
    l = copy.deepcopy(l0); k = ks[r.integers(len(ks))]; _, d = S.perp_pt(xy, k, 0); d0 = S.U(r, 110, 240); be = np.radians(S.side(r)*S.U(r, 25, 155))
    u = np.array([d[0]*np.cos(be) - d[1]*np.sin(be), d[0]*np.sin(be) + d[1]*np.cos(be)]); tp = xy[k] + u*d0
    if not S.inside(tp, 30) or float(np.hypot(*(xy - tp).T).min()) < 45 or not S.far(l, tp, 90): continue
    ang = math.degrees(math.atan2(*(xy[k] - tp)[::-1]))
    l['turret'].append(dict(kind='laser', p=(round(float(tp[0]), 1), round(float(tp[1]), 1)), aim=round(ang, 2), reach=round(d0 + S.U(r, 40, 130), 1), period=120, phase=round(S.U(r, 0, 2), 2)))
    sp = np.array(l['ship']) - tp; al = sp @ (-u)
    if 0 < al < l['turret'][-1]['reach'] + 20 and abs(sp @ np.array([-u[1], u[0]])) < 40: continue
    if S.idle_any(l, 4): continue
    ax, o = S.lattice(l, (4, 8, 4, 15, 4)); g = S.need2(o['res'] == 1); Lw = float(g.any(axis=(1, 2, 3, 4)).mean()); G = int(g.sum())
    sc = G if 0.24 <= Lw <= 0.38 else 0
    print(round(time.time() - t0), round(Lw, 3), G, flush=True)
    if sc and (best is None or sc > best[0]): best = (sc, Lw, l); json.dump(l, open(f't142c_l3_{sys.argv[2]}.json', 'w'))
print('best', best and best[:2])
