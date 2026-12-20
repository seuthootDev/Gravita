# T142j 2차: 허리케인·웜홀 출구·문(은하수 길 입구) 자리를 전체 배치(퍼즐 + 옮긴 피날레 몸체)에서 고름.
#  표본 = 퍼즐 격자 이긴 칸 NS개(t142j_g_7[0]). 목표 = 전체 Goal 비율(허리케인) − 2 × Goal 비율(원본 폭풍). 문 → START 길 = 2차 베지어 + 끝은 정확히 위.
# python t142j_hz2.py <seed> <secs> → t142j_hz2_<seed>.json
import sys, os, json, time, math, copy, numpy as np, sim37, t142i_g as g, t142j_lay as LY
g.W_ = 2160; g.PER = 720
seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed)
st = (12, 10, 3, 20, 3); os.environ['GMIN0'] = str(max(0, LY.REF[3] - 60)); os.environ['GMAX'] = str(LY.REF[3] + 60)
ax, o = g.lattice(copy.deepcopy(LY._l), st); Wi = np.argwhere(o['res'] == 1)
S = [(int(ax[0][i[0]]), int(ax[1][i[1]]), int(ax[2][i[2]]), int(ax[3][i[3]]), int(ax[4][i[4]])) for i in Wi[r.choice(len(Wi), int(os.environ.get('NS', 80)), replace=False)]]
START = LY.START; MF = 3200; FAST = os.environ.get('FAST') == '1'
def bez(P0, h0, P2_):
    P2 = (P2_[0], P2_[1] + 14.0)  # 베지어 끝 = START 바로 아래, 마지막 구간은 정확히 축 위로
    t = (P2[0] - P0[0])/math.cos(h0) if abs(math.cos(h0)) > 1e-3 else -1
    if t <= 20: return None
    P1 = (P2[0], P0[1] + math.sin(h0)*t)
    if P1[1] < P2[1] + 25: return None
    pts = [(round((1-u)**2*P0[0] + 2*(1-u)*u*P1[0] + u*u*P2[0], 2), round((1-u)**2*P0[1] + 2*(1-u)*u*P1[1] + u*u*P2[1], 2)) for u in np.linspace(0, 1, 11)]
    return pts[:-1] + [(float(P2[0]), float(P2[1])), (float(P2_[0]), float(P2_[1]))]
def lay_of(E, HC, spin, rail, hu=True):
    l = LY.base(); l['worm'][1]['p'] = E; l['fin']['p'] = E
    if FAST: l['fin']['p'] = tuple(rail[0]) if rail else (-999.0, -999.0); l['fin']['r'] = float(os.environ.get('FINR', 90))  # 빠른 고리: 상한은 문 둘레부터(길 타기 전에 잘려야)
    l['storm'] = [dict(p=HC, r=40.0, strong=True, spin=spin)] + ([] if hu else [])
    if not hu: l['storm'][0]['item'] = 'ability_off'
    l['rail'] = [dict(pts=rail)] if rail else []; return l
def runs(l):
    res = []; trs = []
    for (L, a1, n1, gg, n2) in S:
        q, xy = g.tr(l, L, L + a1, n1, L + a1 + n1 + gg, n2, maxf=MF); res.append(int(q['res'][0])); trs.append(xy)
    return np.array(res), trs
best = None; t0 = time.time(); n = 0
while time.time() - t0 < secs:
    n += 1
    E = (r.uniform(1350, 1640), r.uniform(430, 690)); hm = math.radians(45.3); fw = np.array([math.cos(hm), math.sin(hm)]); nv = np.array([-fw[1], fw[0]])
    d = r.uniform(*((50, 230) if FAST else (15, 130))); off = r.uniform(*((20, 86) if FAST else (10, 86)))*(1 if r.random() < .5 else -1); spin = 1 if r.random() < .5 else -1
    HC = tuple((np.array(E) + fw*d + nv*off).round(1))
    if not (60 < HC[1] < 700 and HC[0] < START[0] - 120) or math.hypot(HC[0] - LY.HC[0] + 0, 0) < 0: continue
    if min(math.hypot(HC[0] - p['p'][0], HC[1] - p['p'][1]) for p in LY.base()['planets']) < 150: continue
    res0, trs = runs(lay_of(E, HC, spin, None))
    pts = []
    for xy in trs:
        kw = np.where(np.hypot(*(xy - np.array(E)).T) < 3)[0]
        if not len(kw): continue
        xy = xy[kw[0]:]; k = np.where(np.hypot(*(xy - np.array(HC)).T) < 88)[0]
        if len(k) and k.max() + 40 < len(xy): pts.append((xy[k.max() + 1: k.max() + 41]))
        elif len(k) and k.max() + 25 < len(xy) and FAST: pts.append(np.vstack([xy[k.max() + 1:], np.repeat(xy[-1:], 40, 0)])[:40])
    if len(pts) < 0.8*len(S): continue
    for kk in ((2, 5, 9, 14, 20) if FAST else (4, 10, 18, 28)):
        P = np.median([p_[kk] for p_ in pts], axis=0); h0 = np.median([math.atan2(*(p_[kk + 3] - p_[kk])[::-1]) for p_ in pts])
        if not (P[1] > START[1] + 40 and P[0] < START[0] - 15): continue
        rail = bez(tuple(P.round(1)), h0, START)
        if not rail: continue
        resH, _ = runs(lay_of(E, HC, spin, rail)); fr = float((resH == 1).mean())
        if best is not None and fr - 0.0 <= best[0]: continue
        res0, _ = runs(lay_of(E, HC, spin, rail, hu=False)); f0 = float((res0 == 1).mean()); sc = fr - 2*f0
        if best is None or sc > best[0]:
            u, c = np.unique(resH, return_counts=True)
            best = (sc, dict(goal=round(fr, 3), goal_huoff=round(f0, 3), E=[round(E[0], 1), round(E[1], 1)], HC=list(HC), spin=spin, rail=rail, res=dict(zip(u.tolist(), c.tolist()))))
            print(n, round(time.time() - t0), best, flush=True); json.dump(best[1], open(f't142j_hz2_{seed}.json', 'w'), default=float)
print('tries', n, 'sec', round(time.time() - t0))
