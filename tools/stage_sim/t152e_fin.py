# T152e Stage 135 피날레 "거성과 행성 L의 8자"(스펙 6절 "안 되면 → 둘째 거성을 행성 L로"): 은하수 길 출구(0,0)에서 h0 방향·상한 v로
# → 청색 거성 G를 한 방향(s)으로 크게 돌고 → 둘 사이를 넘어 행성 L(K2)을 반대 방향(-s)으로 돌아 8자 → Goal.
# 거성은 가장 커진 코로나(112 + 70 × 1.4 = 210)보다 밖(>= CLR)으로만 돌아 도착 때와 무관. 둘 중 하나만 빼도(거성은 능력 무효도) Goal 못 닿음.
# 드는 방향·자리를 흔들고 플레어 위상을 바꿔도 모두 닿아야 함. 두 거성 8자는 상자가 약 700×1700이라 2160 맵 피날레(약 820)에 안 들어감(이 바퀴 확인).
# python t152e_fin.py <seed> <secs> [W H] → t152e_fin_<seed>.json
import sys, json, time, math, copy, collections, numpy as np, sim42 as M
T1MIN = float(sys.argv[9]) if len(sys.argv) > 9 else 120; R = collections.Counter(); BX = []; K2 = sys.argv[5] if len(sys.argv) > 5 else 'L'; TMIN = float(sys.argv[6]) if len(sys.argv) > 6 else 150; VR = tuple(map(float, sys.argv[8].split(','))) if len(sys.argv) > 8 else (250., 420.)
DH = np.radians([0.]); DV = list(np.arange(0., 8., .5)); OKMIN = .9; PH = [0.0, 1.0, 2.0, 3.0]; CLR = float(sys.argv[7]) if len(sys.argv) > 7 else 228.; LCL = 90.
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def lay(b, sun=None, pl=None, G=None, ph=0.0):
    S = copy.deepcopy(b['sun'] if sun is None else sun)
    for s in S: s['phase'] = ph
    l = dict(ship=(0., 0.), v0=(1., 0.), wb=(-3000, -3000, 6000, 6000), fuel=.1, margin=0., vmax=float(b['v']), planets=copy.deepcopy(b.get('pl', []) if pl is None else pl), sun=S)
    if G is not None: l.update(G=G, GR=40.)
    return l
def path(b, T, dh=0., dx=0., **kw):
    l = lay(b, **kw); a = math.radians(b['h0']) + dh; l['ship'] = (dx*math.cos(a), dx*math.sin(a)); l['v0'] = (b['v']*math.cos(a), b['v']*math.sin(a))
    q = M.run(l, [10**6], [10**6], maxf=T, trace=True); return int(q['res'][0]), int(q['fr'][0]), np.array([[z[i][0] for i in range(4)] for z in q['tr']])
def bodies(b): return [np.array(q['p']) for q in b['sun']] + [np.array(q['p']) for q in b.get('pl', [])]
def turns(X, P, rr=(476, 280)):  # 천체마다 가장 가까운 곳 ±구간(영향권 안)의 방향 변화(도, 부호 = 화면 시계 +)
    hh = np.degrees(np.unwrap(np.arctan2(X[:, 3], X[:, 2]))); out = []
    for i, p in enumerate(P):
        d = np.hypot(*(X[:, :2] - p).T); k = int(np.argmin(d)); o_ = d >= rr[min(i, 1)]; a_ = k; b_ = k
        while a_ > 0 and not o_[a_ - 1]: a_ -= 1
        while b_ < len(d) - 1 and not o_[b_ + 1]: b_ += 1
        out.append((float(hh[b_] - hh[a_]), k, float(d.min())))
    return out
def place(r, b, X, k0, s, kind, n=40):  # 길 X의 k0 뒤 s쪽 옆에 천체 — 돈 각이 s 방향 TMIN~300도이고 몸체·코로나 밖인 것 중 하나
    U = r.uniform; C = []
    for _ in range(n):
        k = min(len(X) - 1, k0 + int(U(10, 110))); h = math.degrees(math.atan2(X[k, 3], X[k, 2]))
        p = X[k, :2] + u(h + 90*s)*(U(230, 560) if kind == 'sun' else U(90, 290)) + u(h)*U(0, 120)
        if any(np.hypot(*(p - q)) < 380 for q in bodies(b)): R['near'] += 1; continue
        b2 = dict(b, sun=b['sun'] + [dict(p=rd(p), strong=True)]) if kind == 'sun' else dict(b, pl=b.get('pl', []) + [dict(p=rd(p), cls=2)])
        c, fr, X2 = path(b2, k0 + 650)
        if len(X2) < k0 + 200: R['short%d_%s' % (c, kind)] += 1; continue
        t = turns(X2, bodies(b2)); X2 = X2[:t[-1][1] + 200]; t = turns(X2, bodies(b2))
        if kind != 'sun' and t[0][2] >= CLR and t[-1][2] >= LCL: R['Lt%d' % (int(t[-1][0]*s)//30*30)] += 1
        if kind != 'sun': R['why_' + ('G' if t[0][2] < CLR else 'Lc' if t[-1][2] < LCL else 'Lt' if not (TMIN < t[-1][0]*s < 300) else 'ok')] += 1
        if min(x[2] for x in t[:len(b2['sun'])]) < CLR or (kind != 'sun' and t[-1][2] < LCL) or not (TMIN < t[-1][0]*s < 300): continue
        C.append((b2, X2, t))
    return C[int(r.integers(len(C)))] if C else None
def placeL(r, b, X, k0, s, n=6):  # 행성 L: 자리 k·앞뒤는 무작위, 옆 거리는 90~300을 4px 걸음으로 훑어 돈 각 TMIN~300(바늘이라 훑음)
    U = r.uniform; C = []
    for _ in range(n):
        k = min(len(X) - 1, k0 + int(U(10, 110))); h = math.degrees(math.atan2(X[k, 3], X[k, 2])); al = U(0, 120)
        for lat in range(90, 300, 4):
            p = X[k, :2] + u(h + 90*s)*lat + u(h)*al
            if any(np.hypot(*(p - q)) < 380 for q in bodies(b)): continue
            b2 = dict(b, pl=b.get('pl', []) + [dict(p=rd(p), cls=2)]); c, fr, X2 = path(b2, k0 + 650)
            if len(X2) < k0 + 120: continue
            t = turns(X2, bodies(b2)); X2 = X2[:t[-1][1] + 200]; t = turns(X2, bodies(b2))
            if t[0][2] < CLR or t[-1][2] < LCL or not (TMIN < t[-1][0]*s < 300): continue
            C.append((b2, X2, t))
    R['Lcand'] += len(C)
    return C[int(r.integers(len(C)))] if C else None
def placeM(r, b, X, k0, s, n=8):  # 자기꼬리 행성(강화 자기장, cls 0): 옆 거리·꼬리 각을 훑어 반대 방향(s) TMIN2~300도
    U = r.uniform; C = []
    for _ in range(n):
        k = min(len(X) - 1, k0 + int(U(5, 90))); h = math.degrees(math.atan2(X[k, 3], X[k, 2])); al = U(0, 140)
        for lat in range(40, 200, 10):
            p = X[k, :2] + u(h + 90*s)*lat + u(h)*al
            if any(np.hypot(*(p - q)) < 330 for q in bodies(b)): continue
            for tl in (h + 180 + s*U(-60, 60), h + 90*s + U(-40, 40), h + U(-40, 40)):
                b2 = dict(b, pl=b.get('pl', []) + [dict(p=rd(p), cls=0, ab='mag', strong=True, spin=s, tail=round(tl % 360, 1))]); c, fr, X2 = path(b2, k0 + 650)
                if len(X2) < k0 + 120: continue
                rr_ = (476 if b['sun'] else 330, 330); t = turns(X2, bodies(b2), rr=rr_); X2 = X2[:t[-1][1] + 200]; t = turns(X2, bodies(b2), rr=rr_)
                if (b['sun'] and t[0][2] < CLR) or t[-1][2] < 100 or not (TMIN < t[-1][0]*s < 300): continue
                C.append((b2, X2, t))
    R['Mcand'] += len(C)
    return C[int(r.integers(len(C)))] if C else None
def build(r, W, H):
    U = r.uniform; s = int(r.choice([-1, 1])); v = round(U(*VR), 1); h0 = round(U(-60, 60), 1)
    b = dict(v=v, h0=h0, s=s, sun=[], pl=[]); _, _, X = path(b, 300)
    o = placeM(r, b, X, 0, s) if K2 == 'MM' else place(r, b, X, 0, s, 'sun')
    if not o: return 'g1'
    b, X, t = o; _, _, X = path(b, 1000); d = np.hypot(*(X[:, :2] - bodies(b)[0]).T); D1 = 480 if b['sun'] else 300
    if not (d[t[0][1]:] > D1).any(): return 'bound'
    k1 = t[0][1] + int(np.argmax(d[t[0][1]:] > D1))
    o = placeM(r, b, X, k1, -s) if K2 in ('M', 'MM') else placeL(r, b, X, k1, -s) if K2 == 'L' else place(r, b, X, k1, -s, 'sun', 60)
    if not o: return 'g2'
    b, X, t = o; P = bodies(b)
    if not (t[0][0]*s > T1MIN and t[1][0]*s < -TMIN and t[0][1] < t[1][1]): print('no8', s, [(round(a), k, round(c)) for a, k, c in t]); return 'no8'
    k2 = t[1][1]; best = None
    for j in range(k2 + 30, min(len(X) - 2, k2 + 300), 6):
        E = rd(X[j, :2])
        if np.hypot(*(np.array(E) - P[0])) < (130 if K2 == 'MM' else 260) or np.hypot(*(np.array(E) - P[1])) < (260 if K2 == 'sun' else 130): R['gnear'] += 1; continue
        q2 = 215 if K2 == 'sun' else 80; T = X[:j, :2]; A = np.vstack([T, P[0] - 130, P[0] + 130, P[1] - 60, P[1] + 60]); bx = np.ptp(A, axis=0)
        if bx[0] > W or bx[1] > H: R['box'] += 1; BX.append(sorted(bx.round().tolist())); continue
        phs = PH[:2] if b['sun'] else [0.0]; al = [path(b, j + 90, 0., dv, G=E, ph=ph) for dv in DV for ph in phs]; ok = float(np.mean([x[0] == 1 for x in al]))
        if ok < OKMIN: R['rob'] += 1; R['rob%d' % int(ok*10)] += 1; continue
        S0 = b['sun']; PL = b['pl']; bad = any(path(b, 1500, pl=PL[:i] + PL[i+1:], G=E)[0] == 1 or path(b, 1500, pl=PL[:i] + [dict(PL[i], item='ability_off')] + PL[i+1:], G=E)[0] == 1 for i in range(len(PL))) if not S0 else  any(path(b, 1500, sun=S, G=E)[0] == 1 for S in ([S0[1:], S0[:1], [dict(S0[0], item='ability_off')] + S0[1:]] + ([[S0[0], dict(S0[1], item='ability_off')]] if len(S0) > 1 else []))) or (bool(b['pl']) and path(b, 1500, pl=[], G=E)[0] == 1)
        if bad: R['bad'] += 1; continue
        frs = [x[1] for x in al if x[0] == 1]; sc = round(ok*3 + min(t[0][0]*s, -t[1][0]*s)/100 - (max(frs) - min(frs))/60 - j/900 - max(bx) / 2000, 2)
        o = dict(b, G=E, n=j, t1=round(t[0][0]), t2=round(t[1][0]), cl=[round(x[2]) for x in t], box=[A.min(0).round().tolist(), A.max(0).round().tolist()], spread=int(max(frs) - min(frs)), ok=round(ok, 3), score=sc)
        if best is None or o['score'] > best['score']: best = o
    return best or 'goal'
if __name__ == '__main__':
    r = np.random.default_rng(int(sys.argv[1])); W, H = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (820., 720.)
    t0 = time.time(); best = []; n = 0; D = {}
    while time.time() - t0 < float(sys.argv[2]):
        n += 1; o = build(r, W, H)
        if isinstance(o, dict): best.append(o); best.sort(key=lambda x: -x['score']); best = best[:20]
        else: D[o] = D.get(o, 0) + 1
    json.dump(best, open(f't152e_fin_{sys.argv[1]}.json', 'w')); print('tried', n, D, 'found', len(best), dict(R)); BX.sort(key=lambda x: x[0] + x[1]); print(BX[:3])
    for b in best[:8]: print({k: b[k] for k in ('score', 'ok', 'v', 'h0', 's', 'n', 't1', 't2', 'cl', 'spread', 'box', 'G')}, [s_['p'] for s_ in b['sun']], [q['p'] for q in b['pl']])
