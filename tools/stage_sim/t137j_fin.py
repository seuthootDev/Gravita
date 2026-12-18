# T137j 피날레 탐색: 웜홀(입구 = 퍼즐 임시 Goal, 출구 X) → 진입 원(X) → 청색 거성 F 둘레 태양풍 띠 3~4 → Goal.
#  평가 = 퍼즐 좋은 승리 표본(L, A, N)을 전체 배치로 처음부터 돌려 Goal(res 1)에 닿는 비율(입력은 퍼즐 밀기 하나뿐).
# python t137j_fin.py <puzzle.json> <ent.npy> <seed> <secs> <out.json> [start.json]
import sys, os, json, time, copy, numpy as np, sim35
lp = json.load(open(sys.argv[1])); E = np.load(sys.argv[2]); r = np.random.default_rng(int(sys.argv[3])); secs = float(sys.argv[4]); out = sys.argv[5]
E = E[E[:, 8] > 0]; idx = r.choice(len(E), min(len(E), int(os.environ.get('NS', 160))), replace=False); E = E[idx]
FG = [s for s in lp['sun'] if s.get('fin')][0]; Fc = np.array(FG['p']); W_, H_ = lp['wb'][2], lp['wb'][3]
vm = np.array([E[:, 6].mean(), E[:, 7].mean()]); vd = vm/np.hypot(*vm)
SWMIN = float(os.environ.get('SWMIN', 250))
def pol(th, R): return Fc + R*np.array([np.cos(np.radians(th)), np.sin(np.radians(th))])
def build(p):
    l = copy.deepcopy(lp); G = np.array(l.pop('G')); X = pol(p['tx'], p['rx'])
    l['worm'] = [dict(p=(float(G[0]), float(G[1])), partner=1, off=(0.0, 0.0), r=26.0), dict(p=(float(X[0]), float(X[1])), partner=0, off=(round(float(vd[0]*30), 1), round(float(vd[1]*30), 1)))]
    l['fin'] = dict(p=(float(X[0]), float(X[1])), r=44.0, vmax=float(p.get('fvm', 600.0)))
    for b in p['bands']:
        c = pol(b['t'], b['r']); l['wind'].append(dict(p=(round(float(c[0]), 1), round(float(c[1]), 1)), size=(b['L'], b['W']), ang=round(float(b['ang']), 2), strong=True, fin=True))
    g = pol(p['tg'], p['rg']); l['G'] = (round(float(g[0]), 1), round(float(g[1]), 1))
    for s in l['sun']:
        if s.get('fin'): s['phase'] = p['ph']; s['on'] = p.get('on', 2.0)
    return l
def valid(p):
    pts = [pol(p['tx'], p['rx']), pol(p['tg'], p['rg'])] + [pol(b['t'], b['r']) for b in p['bands']]
    for q in pts:
        if not (60 < q[0] < W_ - 50 and 50 < q[1] < H_ - 50): return False
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            if np.hypot(*(pts[i] - pts[j])) < 110: return False
    return all(np.hypot(*(q - lp['G'])) > 200 for q in pts)
def score(l, ret=False):
    ok = 0; res = []; part = 0.0
    for L in np.unique(E[:, 0]):
        e = E[E[:, 0] == L]; A = (L + e[:, 1]).astype(int); B = (L + e[:, 1] + e[:, 2]).astype(int)
        q = sim35.run(l, A, B, L=int(L), maxf=int(L) + 2600, trace=True); res += list(q['res'])
        X = np.array([t[0] for t in q['tr']]); Y = np.array([t[1] for t in q['tr']]); ff = np.array(q['fin_f'])
        for i in range(len(A)):
            if ff[i] < 0: continue
            k0 = ff[i] - int(L); k1 = (q['fr'][i] - int(L)) if q['res'][i] else len(X)
            a = np.unwrap(np.arctan2(Y[k0:k1, i] - Fc[1], X[k0:k1, i] - Fc[0])); sw = abs(np.degrees(a[-1] - a[0])) if k1 > k0 + 1 else 0
            part += min(sw, 300)/300/len(E)
            if q['res'][i] == 1 and sw >= SWMIN: ok += 1
    return (ok/len(E), np.bincount(np.array(res, int), minlength=20)) if ret else ok/len(E) + 0.3*part
def idle(l):
    return any(sim35.run(l, [L], [L], L=int(L), maxf=int(L) + 2600)['res'][0] == 1 for L in range(0, 300))
def rand():
    s = int(np.sign(vd[0]*0 + 1)) if r.random() < .5 else -1
    p = dict(s=s, tx=float(np.degrees(np.arctan2(vd[1], vd[0])) - s*90 + r.uniform(-35, 35)), rx=float(r.uniform(270, 340)), ph=round(float(r.uniform(0, 5)), 2), fvm=float(r.uniform(float(os.environ.get('FVMIN', 500)), float(os.environ.get('FVMAX', 600)))), on=round(float(r.uniform(0.6, 2.0)), 2), bands=[])
    t = p['tx']; nb = int(r.integers(3, 5))
    if os.environ.get('TAIL'):  # 출구 바로 뒤 뒷바람 띠(속도를 상한으로 모음)
        nb -= 1; t += s*float(r.uniform(15, 35)); p['bands'].append(dict(t=t, r=p['rx'] + float(r.uniform(-20, 20)), ang=float(np.degrees(np.arctan2(vd[1], vd[0])) + r.uniform(-20, 20)), L=round(float(r.uniform(160, 260)), 1), W=round(float(r.uniform(70, 100)), 1)))
    for i in range(nb):
        t += s*float(r.uniform(40, 95)); tang = t + s*90
        ang = (np.degrees(np.arctan2(-vd[1], -vd[0])) + r.uniform(-40, 40)) if (i == 0 and r.random() < .5) else tang + r.uniform(-45, 45)
        p['bands'].append(dict(t=t, r=float(r.uniform(230, 320)), ang=float(ang), L=round(float(r.uniform(160, 280)), 1), W=round(float(r.uniform(70, 100)), 1)))
    p['tg'] = p['tx'] + s*float(r.uniform(250, 340)); p['rg'] = float(r.uniform(200, 320))
    return p
def mut(p):
    p = copy.deepcopy(p); k = int(r.integers(0, 9)); b = p['bands'][int(r.integers(0, len(p['bands'])))]
    if k == 8:
        if len(p['bands']) < int(os.environ.get('NBMAX', 5)) and r.random() < .5:
            t = float(r.uniform(min(p['tg'], p['tx']), max(p['tg'], p['tx']))); p['bands'].append(dict(t=t, r=float(r.uniform(230, 320)), ang=t + p['s']*90 + float(r.uniform(-45, 45)), L=200.0, W=85.0))
        elif len(p['bands']) > 3: del p['bands'][int(r.integers(0, len(p['bands'])))]
        return p
    if k == 0: p['tx'] += float(r.normal(0, 6)); p['rx'] += float(r.normal(0, 10))
    elif k == 1: b['t'] += float(r.normal(0, 6)); b['r'] += float(r.normal(0, 10))
    elif k == 2: b['ang'] += float(r.normal(0, 8))
    elif k == 3: b['L'] = round(float(np.clip(b['L'] + r.normal(0, 20), 120, 320)), 1); b['W'] = round(float(np.clip(b['W'] + r.normal(0, 8), 60, 110)), 1)
    elif k == 4: p['tg'] += float(r.normal(0, 6)); p['rg'] += float(r.normal(0, 12))
    elif k == 5:
        if r.random() < .5: p['ph'] = round(float(r.uniform(0, 5)), 2)
        else: p['on'] = round(float(np.clip(p.get('on', 2.0) + r.normal(0, 0.3), 0.6, 2.0)), 2)
    elif k == 6: p['fvm'] = float(np.clip(p.get('fvm', 600) + r.normal(0, 40), float(os.environ.get('FVMIN', 500)), float(os.environ.get('FVMAX', 800))))
    else: b['ang'] += float(r.normal(0, 25))
    return p
P0 = json.load(open(sys.argv[6]))['p'] if len(sys.argv) > 6 else None
best = ((score(build(P0)) if not idle(build(P0)) else -1), P0) if P0 else (-1, None); t0 = time.time(); RAND = float(os.environ.get('RAND', 0.5 if P0 is None else 0))
while time.time() - t0 < secs:
    p = rand() if (best[1] is None or r.random() < RAND*(1 - (time.time() - t0)/secs)) else mut(best[1])
    if not valid(p): continue
    sc = score(build(p))
    if sc > best[0] and idle(build(p)): print('idle', round(sc, 3)); continue
    if sc > best[0]:
        best = (sc, p); print(round(time.time() - t0), round(sc, 3), flush=True); json.dump(dict(score=sc, p=p, l=build(p)), open(out, 'w'), default=float, indent=1)
sc, bc = score(build(best[1]), True); print('done', round(sc, 3), 'res', {i: int(c) for i, c in enumerate(bc) if c})
