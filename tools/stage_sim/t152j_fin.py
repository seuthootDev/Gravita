# T152j Stage 140 피날레 "고리 사이 새총 셋"(스펙 6절): 은하수 길 출구(0,0)에서 h0 방향·상한 v(= 출구 속력)로
# → 행성 L 셋을 좌(s)·우(-s)·좌(s)로 번갈아 얕게 스쳐(각 TMIN~TMAX도, 135 교훈: 상한 붙은 스침은 깊게 못 돎) S자 → Goal.
# 출구 앞뒤 0~7.5px(0.5 걸음)에서 Goal >= OKMIN, 행성 하나만 빼도 Goal 0(전 DV). 상자 W×H 안(행성 몸체 + 링 140 여유 포함).
# python t152j_fin.py <seed> <secs> [W H TMIN TMAX vlo,vhi] → t152j_fin_<seed>.json
import sys, json, time, math, collections, numpy as np, sim42 as M
A_ = sys.argv; W = float(A_[3]) if len(A_) > 3 else 820.; H = float(A_[4]) if len(A_) > 4 else 700.
TMIN = float(A_[5]) if len(A_) > 5 else 25.; TMAX = float(A_[6]) if len(A_) > 6 else 90.; VR = tuple(map(float, A_[7].split(','))) if len(A_) > 7 else (200., 320.)
DV = list(np.arange(0., 8., .5)); OKMIN = float(__import__('os').environ.get('OKMIN', .9)); LCL = 95.; RI = 280.; SEP = float(__import__('os').environ.get('SEP', 400)); RING = float(__import__('os').environ.get('RING', 140)); R = collections.Counter(); BX = []
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def path(b, T, dx=0., pl=None, G=None):
    a = math.radians(b['h0']); l = dict(ship=(dx*math.cos(a), dx*math.sin(a)), v0=(b['v']*math.cos(a), b['v']*math.sin(a)), wb=(-3000, -3000, 6000, 6000),
        fuel=.1, margin=0., vmax=float(b['v']), planets=[dict(p=q, cls=2) for q in (b['pl'] if pl is None else pl)])
    if G is not None: l.update(G=G, GR=40.)
    q = M.run(l, [10**6], [10**6], maxf=T, trace=True); return int(q['res'][0]), int(q['fr'][0]), np.array([[z[i][0] for i in range(4)] for z in q['tr']])
def turns(X, P):  # 행성마다 영향권 안 구간의 방향 변화(도, + = 화면 시계), 가장 가까운 프레임, 거리
    hh = np.degrees(np.unwrap(np.arctan2(X[:, 3], X[:, 2]))); out = []
    for p in P:
        d = np.hypot(*(X[:, :2] - np.array(p)).T); k = int(np.argmin(d)); o_ = d >= RI; a_ = b_ = k
        while a_ > 0 and not o_[a_ - 1]: a_ -= 1
        while b_ < len(d) - 1 and not o_[b_ + 1]: b_ += 1
        out.append((float(hh[b_] - hh[a_]), k, float(d.min()), b_))
    return out
def place(r, b, X, k0, s, n=6):
    U = r.uniform; C = []
    for _ in range(n):
        k = min(len(X) - 1, k0 + int(U(3, 25 if k0 == 0 else 45))); h = math.degrees(math.atan2(X[k, 3], X[k, 2])); al = U(0, 100)
        for lat in range(70, 290, 4):
            p = rd(X[k, :2] + u(h + 90*s)*lat + u(h)*al)
            if any(math.dist(p, q) < SEP for q in b['pl']): R['sep'] += 1; continue
            b2 = dict(b, pl=b['pl'] + [p]); c, fr, X2 = path(b2, k0 + 500)
            t = turns(X2, b2['pl'])
            if c != 0 and fr < t[-1][3] + 20: R['die'] += 1; continue
            if any(x[2] < LCL for x in t) or not (TMIN < t[-1][0]*s < TMAX): R['ang'] += 1; continue
            if any(abs(x[0]) > TMAX or x[0]*si < TMIN*.6 for x, si in zip(t[:-1], b['ss'])): R['prev'] += 1; continue
            C.append((b2, X2, t))
    R['cand%d' % len(b['pl'])] += len(C)
    return C[int(r.integers(len(C)))] if C else None
def build(r):
    U = r.uniform; s = int(r.choice([-1, 1])); b = dict(v=round(U(*VR), 1), h0=round(U(-40, 40), 1), s=s, pl=[], ss=[])
    _, _, X = path(b, 300); k0 = 0
    for i in range(3):
        si = s if i % 2 == 0 else -s; o = place(r, b, X, k0, si)
        if not o: return 'p%d' % i
        b, X, t = o; b['ss'] = b['ss'] + [si]; k0 = t[-1][3]
    _, _, X = path(b, k0 + 300); t = turns(X, b['pl']); P = [np.array(q) for q in b['pl']]; best = None
    for j in range(t[-1][3] - 10, min(len(X) - 2, t[-1][3] + 200), 5):
        E = rd(X[j, :2])
        if min(np.hypot(*(np.array(E) - q)) for q in P) < 140: R['gnear'] += 1; continue
        A = np.vstack([X[:j, :2]] + [q + d for q in P for d in ((-RING, -RING), (RING, RING))]); bx = np.ptp(A, axis=0)
        if bx[0] > W or bx[1] > H:
            if bx[1] > W or bx[0] > H: R['box'] += 1; BX.append(sorted(bx.round().tolist())); continue
        al = [path(b, j + 90, dv, G=E) for dv in DV]; ok = float(np.mean([x[0] == 1 for x in al]))
        if ok < OKMIN: R['rob%d' % int(ok*10)] += 1; continue
        mx = max(float(np.mean([path(b, j + 400, dv, pl=b['pl'][:i] + b['pl'][i+1:], G=E)[0] == 1 for dv in DV[::3]])) for i in range(3))
        if mx > 0: R['bad'] += 1; continue
        frs = [x[1] for x in al if x[0] == 1]; ang = [abs(x[0]) for x in t]
        sc = round(ok*3 + min(ang)/60 - (max(frs) - min(frs))/30 - j/900 - max(bx)/2000 + min(x[2] for x in t)/400, 3)
        o = dict(v=b['v'], h0=b['h0'], s=s, pl=b['pl'], G=E, n=j, ang=[round(x[0]) for x in t], cl=[round(x[2]) for x in t], box=[A.min(0).round().tolist(), A.max(0).round().tolist()], spread=int(max(frs) - min(frs)), ok=round(ok, 3), score=sc)
        if best is None or o['score'] > best['score']: best = o
    return best or 'goal'
if __name__ == '__main__':
    r = np.random.default_rng(int(A_[1])); t0 = time.time(); best = []; n = 0; D = collections.Counter()
    while time.time() - t0 < float(A_[2]):
        n += 1; o = build(r)
        if isinstance(o, dict): best.append(o); best.sort(key=lambda x: -x['score']); best = best[:20]
        else: D[o] += 1
    json.dump(best, open(f't152j_fin_{A_[1]}.json', 'w')); print('tried', n, dict(D), 'found', len(best), dict(R)); BX.sort(key=lambda x: x[0]+x[1]); print(BX[:3])
    for b in best[:8]: print({k: b[k] for k in ('score', 'ok', 'v', 'h0', 's', 'n', 'ang', 'cl', 'spread', 'box', 'G', 'pl')})
