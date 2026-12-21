# T147j 피날레 "꼬리 레일과 바뀌는 출구": 은하수 길 출구(0,0)에서 h0 방향·상한 v로 → 자기꼬리 행성 셋(같은 방향으로 감음) → 둘째 불안정 웜홀 입구(E) → 출구(F) → Goal.
# 셋 중 하나만 능력을 끄거나 빼도 입구에 못 닿는 배치를 찾는다. 드는 방향·속도를 조금 흔들어도 닿아야 함. python t147j_fin.py <seed> <secs> → t147j_fin_<seed>.json
import sys, json, time, math, copy, numpy as np, t147j_fast as F
M = F.M; DH = np.radians([0, -3., 1.5, -1.5]); DV = [0., 5.]  # 길 출구에서 재면 방향 -4~0도, 자리 0~5px 앞
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def lay(b, pl=None, E=None): l = dict(ship=(0., 0.), v0=(1., 0.), wb=(-3000, -3000, 6000, 6000), fuel=.1, margin=0., vmax=float(b['v']), planets=b['pl'] if pl is None else pl); l.update(dict(G=E, GR=40.) if E else {}); return l
def path(b, T, dh=0., dx=0., **kw):
    l = lay(b, **kw); a = math.radians(b['h0']) + dh; l['ship'] = (dx*math.cos(a), dx*math.sin(a)); l['v0'] = (b['v']*math.cos(a), b['v']*math.sin(a)); q = M.run(l, [10**6], [10**6], maxf=T, trace=True); return int(q['res'][0]), int(q['fr'][0]), np.array([[z[i][0] for i in range(4)] for z in q['tr']])
def build(r):
    U = r.uniform; s = int(r.choice([-1, 1])); b = dict(v=round(U(190, 280), 1), h0=round(U(-80, 80), 1), pl=[], s=s); k0 = 0; turn = 0
    for i in range(3):
        _, _, X = path(b, k0 + 140); ok = 0
        for _ in range(8):
            j = k0 + int(U(12 if i == 0 else 35, 75)); j = min(j, len(X) - 1); h = math.degrees(math.atan2(X[j, 3], X[j, 2])); n = u(h + 90)
            p = X[j, :2] + U(-190, 190)*n + U(-20, 60)*u(h); tail = round((h + U(-70, 70) + (180 if r.random() < .3 else 0)) % 360, 1)
            if any(np.hypot(*(p - np.array(q['p']))) < 210 for q in b['pl']) or np.hypot(*p) < 75: continue
            b2 = dict(b, pl=b['pl'] + [dict(p=rd(p), cls=0, ab='mag', strong=True, spin=s, tail=tail)]); c, fr, X2 = path(b2, j + 230)
            if c or len(X2) < j + 200: continue
            d = np.hypot(*(X2[:len(X), :2] - X[:len(X2), :2]).T); e = np.where(d > 25)[0]
            if not len(e): continue
            hh = np.unwrap(np.arctan2(X2[:, 3], X2[:, 2])); g = math.degrees(hh[min(len(hh)-1, j + 90)] - hh[k0])
            if g*s < 30: continue
            b = b2; k0 = j + int(U(25, 60)); ok = 1; break
        if not ok: return i
    _, _, X = path(b, k0 + 200)
    for j in range(k0 + 15, min(len(X), k0 + 130), 6):
        E = rd(X[j, :2])
        if min(np.hypot(*(np.array(E) - np.array(q['p']))) for q in b['pl']) < 100 or np.hypot(*E) < 150: continue
        al = [path(b, j + 60, h, v, E=E) for h in DH for v in DV]
        if not all(a[0] == 1 for a in al): continue
        V = np.array([a[2][-1, 2:] for a in al]); sp = np.hypot(*V.T).min()/b['v']; hd = np.degrees(np.unwrap(np.arctan2(V[:, 1], V[:, 0]))); hs = float(np.ptp(hd))
        if sp < .6 or hs > 14: continue
        dr = 0; bad = 0
        for i in range(3):
            for md in ('off', 'orig'):
                pl = copy.deepcopy(b['pl']); pl[i].update(ab=None) if md == 'off' else pl[i].update(item='ability_off')
                hit = path(b, 1200, pl=pl, E=E)[0] == 1; bad += hit and md == 'off'; dr += hit
        if bad: continue
        T = X[:j, :2]; hh = np.unwrap(np.arctan2(X[:j, 3], X[:j, 2])); P = np.array([q['p'] for q in b['pl']]); A = np.vstack([T, P - 45, P + 45]); bx = np.ptp(A, axis=0)
        frs = [a[1] for a in al]
        return dict(b, E=E, n=j, he=round(float(hd.mean()), 1), hs=round(hs, 1), sp=round(float(sp), 2), turn=round(math.degrees(hh[-1] - hh[0])), orig_ok=dr, spread=int(max(frs) - min(frs)), box=[A.min(0).round().tolist(), A.max(0).round().tolist()], score=round(sp - hs/12 + abs(math.degrees(hh[-1] - hh[0]))/100 - .8*dr - max(0, bx[1] - 560)/60 - max(0, bx[0] - 620)/60 - max(0, abs(math.degrees(hh[-1] - hh[0])) - 330)/20, 2))
    return 'end'
if __name__ == '__main__':
    r = np.random.default_rng(int(sys.argv[1])); t0 = time.time(); best = []; n = 0; D = {}
    while time.time() - t0 < float(sys.argv[2]):
        n += 1; o = build(r)
        if isinstance(o, dict): best.append(o); best.sort(key=lambda x: -x['score']); best = best[:20]
        else: D[o] = D.get(o, 0) + 1
    json.dump(best, open(f't147j_fin_{sys.argv[1]}.json', 'w')); print('tried', n, D, 'found', len(best))
    for b in best[:8]: print({k: b[k] for k in ('score', 'v', 'h0', 'n', 'he', 'hs', 'sp', 'turn', 'orig_ok', 'spread', 'box', 'E', 's')}, [(q['p'], q['tail']) for q in b['pl']])
