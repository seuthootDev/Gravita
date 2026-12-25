# T156e Stage 145 피날레 "초대질량 나선 + 반사판 Z"(스펙 5절, 설계 docs/stages/stage145.md).
# 초대질량 (0,0). 은하수 길 출구 = (0,-r)에서 +x 방향을 tilt도 바깥으로, 속력 v(= 피날레 vmax, 상한이 근점 에너지를 깎아 갇힘).
# 첫 바퀴는 크게(영향권 가장자리), 그 뒤 원반 고리 밖에서 작게 감김 → 감은 각 WA~WB 자리(앞 길과 CL 넘게 떨어짐)에 가속 반사판 1이 밖으로
# → 반사판 2가 반대로 꺾어 Z → 강화 자기장 행성(자기꼬리)이 감아 Goal. 무엇 하나 빼도 Goal 0, 출구 앞뒤 0~7.5px Goal >= OKMIN.
# python t156e_fin.py <seed> <secs> [W H] → t156e_fin_<seed>.json   (env WA WB CL OKMIN VR RR MCLS)
import sys, os, json, time, math, collections, numpy as np, sim42 as M
A_ = sys.argv if __name__ == '__main__' else []; W = float(A_[3]) if len(A_) > 3 else 1100.; H = float(A_[4]) if len(A_) > 4 else 700.
E = os.environ.get; WA, WB = float(E('WA', 470)), float(E('WB', 610)); CL = float(E('CL', 90)); OKMIN = float(E('OKMIN', .9))
VR = tuple(map(float, E('VR', '320,380').split(','))); RR = tuple(map(float, E('RR', '225,265').split(','))); MCLS = int(E('MCLS', 1))
DV = list(np.arange(0., float(E('DVX', 6.5)), .5)); RL = float(E('RL', 80)); VIN = float(E('VIN', 40)); FMAX = float(E('FMAX', 999)); R = collections.Counter(); GR = 26.


def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))


def lay(b, dx=0., dvs=0., refl=(0, 1), mag=True, G=None):
    # 은하수 길(RL px, 끝 E = (0,-r), tilt 방향) 입구 앞 10+dx px에서 v + VIN + dvs로 날아옴 — 피날레 상한 v가 출구에서 속력을 자름(엔진 그대로)
    a = math.radians(-b['tilt']); u = (math.cos(a), math.sin(a)); E_ = (0., -b['r']); B_ = (E_[0] - RL*u[0], E_[1] - RL*u[1])
    v = b['v'] + VIN + dvs; bk = 10. + dx
    l = dict(ship=(B_[0] - bk*u[0], B_[1] - bk*u[1]), v0=(v*u[0], v*u[1]), wb=(-5000, -5000, 10000, 10000), fuel=.1, margin=0.,
             vmax=450., smbh=[dict(p=(0., 0.), phase=0.)], refl=[b['refl'][i] for i in refl if i < len(b.get('refl', []))],
             planets=[b['mag']] if (mag and b.get('mag')) else [], rail=[dict(pts=[B_, E_])], fin=dict(p=B_, r=40., vmax=b['v']))
    if G is not None: l.update(G=G, GR=GR)
    return l


def path(l, T):
    q = M.run(l, [10**6], [10**6], maxf=T, trace=True)
    return int(q['res'][0]), int(q['fr'][0]), np.array([[z[i][0] for i in range(4)] for z in q['tr']])


def hd(X): return np.degrees(np.unwrap(np.arctan2(X[:, 3], X[:, 2])))


def bounce(X, j):  # j 근처에서 방향이 40도 넘게 바뀐 첫 프레임
    h = hd(X)
    for k in range(max(1, j - 4), min(len(X) - 1, j + 8)):
        if abs(h[k] - h[k - 1]) > 40: return k
    return -1


def mkrefl(X, j, hout, ln):
    hin = math.degrees(math.atan2(X[j, 3], X[j, 2])); al = math.radians((hin + hout)/2)
    return dict(p=rd(X[j, :2] + X[j, 2:]/60*1.5), ang=round(al, 4), len=round(ln, 1), boost=True)


def build(r):
    U = r.uniform; b = dict(v=round(U(*VR), 1), r=round(U(*RR), 1), tilt=round(U(0, 15), 1), refl=[])
    c, fr, X = path(lay(b), 900)
    if c != 0: return 'die0'
    d = np.hypot(X[:, 0], X[:, 1]); th = np.degrees(np.unwrap(np.arctan2(X[:, 1], X[:, 0])) - math.atan2(X[0, 1], X[0, 0]))
    if d[th < 360].max() < 330: return 'small'
    if d[th < 360].max() > FMAX: return 'big'
    js = [j for j in np.where((th >= WA) & (th <= WB))[0] if j > 80 and np.hypot(*(X[:j-50, :2] - X[j, :2]).T).min() >= CL]
    if not js: return 'cl'
    j = int(r.choice(js)); rho = math.degrees(math.atan2(X[j, 1], X[j, 0]))
    b['refl'] = [mkrefl(X, j, rho + U(-60, 60), U(90, 120))]
    c, fr, X1 = path(lay(b, refl=(0,)), j + 400); k1 = bounce(X1, j)
    if k1 < 0: return 'nob1'
    d1 = np.hypot(X1[:, 0], X1[:, 1]); ko = [k for k in range(k1, len(X1)) if d1[k] >= 390]
    if not ko or ko[0] - k1 > 150 or (c != 0 and fr < ko[0] + 60): return 'esc'
    ko = ko[0]; h1 = hd(X1); s1 = np.sign(((h1[k1 + 1] - h1[k1 - 1]) + 180) % 360 - 180)
    k2 = min(len(X1) - 2, ko + int(U(5, 45))); hin2 = math.degrees(math.atan2(X1[k2, 3], X1[k2, 2]))
    b['refl'].append(mkrefl(X1, k2, hin2 - s1*U(50, 110), U(90, 120)))
    c, fr, X2 = path(lay(b), k2 + 400); kb = bounce(X2, k2)
    if kb < 0 or (c != 0 and fr < kb + 60): return 'nob2'
    km = min(len(X2) - 2, kb + int(U(15, 45))); hm = math.degrees(math.atan2(X2[km, 3], X2[km, 2])); C = []
    nv = np.array([-math.sin(math.radians(hm)), math.cos(math.radians(hm))])
    for sp in (-1, 1):
        for lat in range(30, 230, 10):
            for side in (-1, 1):
                p = X2[km, :2] + lat*side*nv
                if np.hypot(*p) < 520 or min(math.dist(p, q['p']) for q in b['refl']) < 120: continue
                b2 = dict(b, mag=dict(p=rd(p), cls=MCLS, ab='mag', strong=True, spin=sp, tail=round(hm + 180, 1)))
                c, fr, X3 = path(lay(b2), km + 300); h3 = hd(X3)
                if c != 0 and fr < km + 120: R['mdie'] += 1; continue
                tt = h3[min(len(h3) - 1, km + 150)] - h3[km]
                if abs(tt) < 40 or abs(tt) > 160: R['mturn'] += 1; continue
                C.append((b2, X3, tt))
    if not C: return 'mag'
    best = None
    for b, X3, tt in C:
        P = [np.array(b['mag']['p'])] + [np.array(q['p']) for q in b['refl']]
        TR = []
        for dx in DV:  # 출구 앞뒤 dx 궤적(Goal 없이) — Goal은 물리를 안 바꾸니 궤적에서 닿음을 잼
            c, fr, Xd = path(lay(b, dx), km + 260); TR.append(Xd[:fr] if c != 0 else Xd)
        for jg in range(km + 40, min(len(X3) - 2, km + 200), 4):
            G = rd(X3[jg, :2])
            if np.hypot(*G) < 430 or min(np.hypot(*(np.array(G) - q)) for q in P) < 110: R['gnear'] += 1; continue
            ok = float(np.mean([len(T) > 0 and np.hypot(*(T[:, :2] - np.array(G)).T).min() < GR - 2 for T in TR]))
            if ok < OKMIN: R['rob%d' % int(ok*10)] += 1; continue
            A = np.vstack([X3[:jg, :2]] + [q + dd for q in P for dd in ((-60, -60), (60, 60))]); bb = None
            for ang in range(0, 180, 5):
                ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); Q = A @ np.array([[ca, -sa], [sa, ca]]); bx = np.ptp(Q, axis=0)
                if bx[0] <= W and bx[1] <= H and (bb is None or bx[0] + bx[1] < bb[1][0] + bb[1][1]): bb = (ang, bx)
            if bb is None: R['box'] += 1; continue
            al = [path(lay(b, dx, G=G), jg + 90)[0] for dx in DV]; ok = float(np.mean([x == 1 for x in al]))
            if ok < OKMIN: R['rbx'] += 1; continue
            offs = [path(lay(b, refl=rf, mag=mg, G=G), jg + 600)[0] == 1 for rf, mg in (((1,), True), ((0,), True), ((0, 1), False))]
            if any(offs): R['bad' + ''.join(str(int(x)) for x in offs)] += 1; continue
            dvs = [int(path(lay(b, 0., dvs=s, G=G), jg + 400)[0] == 1) for s in (-30, 20, 60)]
            sc = round(ok*3 + sum(dvs) - jg/1500 - (bb[1][0] + bb[1][1])/3000 + abs(tt)/200, 3)
            o = dict(b, G=G, n=jg, rot=bb[0], box=[round(float(x)) for x in bb[1]], ok=round(ok, 3), dvs=dvs, turn=round(float(tt)), score=sc)
            if best is None or sc > best['score']: best = o
    return best or 'goal'


if __name__ == '__main__':
    r = np.random.default_rng(int(A_[1])); t0 = time.time(); best = []; n = 0; D = collections.Counter()
    while time.time() - t0 < float(A_[2]):
        n += 1; o = build(r)
        if isinstance(o, dict): best.append(o); best.sort(key=lambda x: -x['score']); best = best[:20]
        else: D[o] += 1
    json.dump(best, open(f't156e_fin_{A_[1]}.json', 'w')); print('tried', n, dict(D), 'found', len(best), dict(R))
    for b in best[:6]: print({k: b[k] for k in ('score', 'ok', 'dvs', 'v', 'r', 'tilt', 'n', 'turn', 'rot', 'box', 'G')})
