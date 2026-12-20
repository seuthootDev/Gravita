# T142j 2차: 허리케인을 웜홀 출구 → 은하수 길 입구(문) 사이에 둠. 입구 도착 속도 표본(WIN_IN 후보의 이긴 칸)을 출구 점 E에서 쏘고
#  고리(spin)가 꺾어 문(반경 GATE = 20 + REACH)에 닿는 비율(허리케인) vs 원본 폭풍(고리 없음)에서 닿는 비율을 잼.
# python t142j_hz.py <cand.json> <idx> <secs> → t142j_hz_pick.json
import sys, json, numpy as np, math, os, time, sim37, t142i_g as g
g.W_ = 2160; g.PER = 720
s, l = json.load(open(sys.argv[1]))[int(sys.argv[2])]; secs = float(sys.argv[3])
st = (12, 10, 3, 20, 3); os.environ['GMIN0'] = str(max(0, l['ref'][3] - 60)); os.environ['GMAX'] = str(l['ref'][3] + 60)
ax, o = g.lattice(l, st); Wi = np.argwhere(o['res'] == 1); r = np.random.default_rng(1); V = []
for idx in Wi[r.choice(len(Wi), min(int(os.environ.get('NS', 200)), len(Wi)), replace=False)]:
    L = ax[0][idx[0]]; a1, n1, gg, n2 = ax[1][idx[1]], ax[2][idx[2]], ax[3][idx[3]], ax[4][idx[4]]
    q, xy = g.tr(l, L, L + a1, n1, L + a1 + n1 + gg, n2, maxf=1600); v = (xy[-1] - xy[-2])*60; V.append(v)
V = np.array(V)
SLOW = float(os.environ.get('SLOW', 0))
if SLOW: V = V/np.hypot(*V.T)[:, None]*SLOW
print('samples', len(V), 'heading mean', round(math.degrees(math.atan2(*V.mean(0)[::-1])), 1))
E = np.array([1450.0, 600.0]); GATE = 20.0 + 18.0
def base(v, storm):
    return dict(ship=tuple(E), v0=(float(v[0]), float(v[1])), wb=(0, 0, 2160, 756), fuel=0.5, margin=160.0, vmax=(SLOW or l['vmax']),
                planets=[], geo=[], storm=storm, smbh=[], turret=[], clouds=[], worm=[], G=(-999.0, -999.0), GR=1.0)
def traces(storm):
    out = []
    for v in V:
        q, xy = g.tr(base(v, storm), 0, maxf=int(os.environ.get('MF', 70))); out.append((q['res'][0], xy))
    return out
hm = math.atan2(*V.mean(0)[::-1]); fw = np.array([math.cos(hm), math.sin(hm)]); nv = np.array([-fw[1], fw[0]])
best = None; t0 = time.time(); n = 0
while time.time() - t0 < secs:
    n += 1; d = r.uniform(float(os.environ.get('D0', 60)), float(os.environ.get('D1', 220))); off = r.uniform(float(os.environ.get("OF0", 55)), 86)*(1 if r.random() < .5 else -1); spin = 1 if r.random() < .5 else -1
    C = E + fw*d + nv*off; storm = [dict(p=(float(C[0]), float(C[1])), r=40.0, strong=True, spin=spin)]
    T = traces(storm); T0 = traces([dict(storm[0], item='ability_off')])
    # 고리를 나온 뒤 30~150px 점들 중 문 자리 후보(표본 궤적의 중앙값 점)
    pts = []
    for res, xy in T:
        dh = np.hypot(*(xy - C).T); k = np.where(dh < 88)[0]
        KG = int(os.environ.get('KG', 15))
        if res == 0 and len(k) and k.max() + KG < len(xy): pts.append(xy[k.max() + 1: k.max() + KG + 1])
    if len(pts) < 0.8*len(V): continue
    for kk in [int(x) for x in os.environ.get('KK', '3,6,10,14').split(',')]:
        P = np.median([p_[kk] for p_ in pts], axis=0)
        if np.hypot(*(P - C)) < 100: continue
        hit = np.mean([res == 0 and np.hypot(*(xy - P).T).min() < GATE for res, xy in T])
        hit0 = np.mean([res == 0 and np.hypot(*(xy - P).T).min() < GATE for res, xy in T0])
        ang = np.mean([g.turned(xy, 0, len(xy) - 2) for res, xy in T if res == 0])
        sc = hit - 2*hit0 - (0 if math.degrees(ang) >= float(os.environ.get("TMIN", 0)) else 5)
        if best is None or sc > best[0]:
            best = (sc, dict(hit=round(float(hit), 3), hit0=round(float(hit0), 3), turn=round(math.degrees(ang), 1), E=E.tolist(), C=C.round(1).tolist(), spin=spin, gate=P.round(1).tolist(), d=round(d), off=round(off)))
            print(n, best, flush=True)
json.dump(dict(best=best[1], V=V.tolist(), cand=[sys.argv[1], int(sys.argv[2])]), open(os.environ.get('OUT', 't142j_hz_pick.json'), 'w'))
print('tries', n)
