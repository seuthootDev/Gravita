# T147e 피날레 "번개 사다리": 출구 E 고정, 드는 방향 ±SPR° 다발 → 강화 블루 S/M 넷을 지그재그(꺾임 부호가 번갈아)로 하나씩 붙임(퍼짐이 가장 작은 것) → Goal.
# python t147e_fin.py <seed> <secs> → t147e_fin_<seed>.json. 좌표는 출구 (0,0)·드는 방향 0° 기준(나중에 돌리고 옮김).
import sys, json, time, math, copy, numpy as np, t147e_fast as F
sim = F._sim40e; import os; SPR = float(os.environ.get('SPR', 10)); TH = np.radians(np.linspace(-SPR, SPR, 29)); GR = 44.0
def lay(js, v, G=None, item=None):
    pl = [dict(p=j['p'], cls=j['cls'], ab='blue', strong=True, dir=j['dir'], **({'item': item} if item else {})) for j in js]
    return dict(ship=(0., 0.), v0=(v, 0.), wb=(-3000, -3000, 6000, 6000), fuel=.5, margin=0., vmax=float(v), planets=pl, **({'G': G} if G else {}))
def paths(js, v, T=500, **kw):   # 방향 29개를 한 호출로(v0 2n칸)
    l = lay(js, v, **kw); l['v0'] = np.stack([v*np.cos(TH), v*np.sin(TH)], 1).ravel(); n = len(TH)
    q = sim.run(l, np.full(n, 10**6), np.full(n, 10**6), maxf=T, trace=True); X = np.array([a[:4] for a in q['tr']])  # (t, 4, n)
    return [(int(q['res'][e]), X[:int(q['fr'][e]) if q['res'][e] else len(X), :, e]) for e in range(n)]
DBG = {}
def ang(d): return (d + 180) % 360 - 180
def expand(r, js, v, P, t0, sgn, n=40):
    mid = P[14][1]; out = []
    for _ in range(n):
        if len(mid) - 2 <= t0 + 16: break
        k = int(r.integers(t0 + 15, min(t0 + 75, len(mid) - 2))); c = mid[k, :2]; h = math.degrees(math.atan2(mid[k, 3], mid[k, 2])); cls = 0 if r.random() < .8 else 1
        d = h + sgn*r.uniform(20, 110); u = np.array([math.cos(math.radians(d)), math.sin(math.radians(d))]); w = np.array([-u[1], u[0]])
        p = c - u*r.uniform(90, 172) + w*r.uniform(-15, 15)
        if np.hypot(*p) < 90 or any(np.hypot(*(p - np.array(j['p']))) < 190 for j in js): continue
        j2 = js + [dict(p=(round(float(p[0]), 1), round(float(p[1]), 1)), cls=cls, dir=round(ang(d), 1))]
        Q = paths(j2, v, k + 90); ok = [q for q in Q if q[0] == 0]
        if len(ok) < 28: DBG['hit'] = DBG.get('hit', 0) + 1; continue
        E = np.array([q[1][k + 60] for q in ok]); h2 = np.degrees(np.unwrap(np.arctan2(E[:, 3], E[:, 2]))); m = len(ok)//2
        tn = sgn*ang(h2[m] - h)
        A = np.array([j['p'] for j in j2] + [E[m, :2]] + [(0, 0)]); bb = np.ptp(A, axis=0)
        hr = np.degrees(np.unwrap(np.arctan2(Q[14][1][t0:k+60, 3], Q[14][1][t0:k+60, 2]))); mn = min(tn, 70)
        if np.ptp(hr) > 150: DBG['spin'] = DBG.get('spin', 0) + 1; continue
        if tn < 20: DBG['tn'] = DBG.get('tn', 0) + 1; continue
        if min(bb) > 640 or max(bb) > 1000: continue
        out.append((float(E[:, :2].std(0).sum() + 2*h2.std() - 0.4*min(tn, 70) + .02*bb.max()), j2, Q, k + 55, -sgn))
    return out
def finish(js, v, P, t0):
    mid = P[14][1]; bg = (0, None)
    for k in range(t0 + 10, min(t0 + 95, len(mid)), 3):
        c = mid[k, :2]
        if min(np.hypot(*(c - np.array(j['p']))) for j in js) < 85: continue
        n = np.mean([len(q[1]) > k and np.hypot(*(q[1][:, :2] - c).T).min() < GR - 6 for q in P])
        if n >= bg[0]: bg = (n, (round(float(c[0]), 1), round(float(c[1]), 1)))
    if bg[0] < .9: return None
    G = bg[1]; fr = float(np.mean([q[0] == 1 for q in paths(js, v, 900, G=G)]))
    offs = [float(np.mean([q[0] == 1 for q in paths(js[:i] + js[i+1:], v, 900, G=G)])) for i in range(len(js))]
    orig = float(np.mean([q[0] == 1 for q in paths(js, v, 900, G=G, item='ability_off')])); bb = np.ptp(np.array([j['p'] for j in js] + [G, (0, 0)]), axis=0)
    return dict(js=js, v=round(v, 1), G=G, fr=fr, offs=offs, orig=orig, bb=bb.tolist(), score=fr - .3*max(offs) - .1*orig - .0002*float(bb.max()))
def search(r):
    v = float(r.uniform(190, 330)); best = []
    S = [(0, [], paths([], v, 160), 0, r.choice([-1, 1]))]
    for i in range(4):
        N = []
        for s in S: N += expand(r, s[1], v, s[2], s[3], s[4], 60 if i == 0 else 45)
        N.sort(key=lambda x: x[0]); S = N[:8]; DBG[i] = DBG.get(i, 0) + bool(S)
        if not S: return best
    return [o for o in (finish(s[1], v, s[2], s[3]) for s in S) if o]
if __name__ == '__main__':
    r = np.random.default_rng(int(sys.argv[1])); t0 = time.time(); best = []; n = 0
    while time.time() - t0 < float(sys.argv[2]):
        n += 1; o = search(r)
        if o: best += o; best.sort(key=lambda x: -x['score']); json.dump(best[:12], open(f't147e_fin_{sys.argv[1]}.json', 'w'))
    print('tried', n, 'found', len(best), DBG)
    for b in best[:6]: print(round(b['score'], 3), 'fr', round(b['fr'], 3), 'v', b['v'], 'off', np.round(b['offs'], 2).tolist(), 'orig', round(b['orig'], 2), 'bb', np.round(b['bb']).tolist())
