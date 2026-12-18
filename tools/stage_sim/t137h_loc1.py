# T137h 본 맵 1 국소 탐색: 블랙홀·태양풍 띠·펄서·레이저 위상·v0를 조금 흔들어 점수 = 방치 코어 0 · 창 0.2~0.4 · 깊이 · 밀리초 펄서/태양풍 관여.
# python t137h_loc1.py <in.json> <idx> <seed> <secs> <out.json>   (in = 생성기 목록이면 idx번째, 하나짜리 lay json이면 idx 무시)
import sys, os, json, time, copy, numpy as np
import t137h_g1 as S
d = json.load(open(sys.argv[1])); l0 = d[int(sys.argv[2])][1] if isinstance(d, list) else d
r = np.random.default_rng(int(sys.argv[3])); secs = float(sys.argv[4]); out = sys.argv[5]
def jit(p, s): return (float(p[0] + r.normal(0, s)), float(p[1] + r.normal(0, s)))
def ev(l):
    st = (3, 4, 2); ax, R, CF = S.lattice(l, st); W = R == 17
    idl = W[..., 0].any(1); W = W & ~idl[:, None, None]
    if W.sum() < 30: return 0, None
    s = dict(idle=int(idl.sum()), W=int(W.sum()), Lw=round(float(W.any(axis=(1, 2)).mean()), 3), d=round(S.depth(W, st), 1))
    W2 = S.lattice(S.variant(l, 'ms_off'), st)[1] == 17; s['ms'] = round(float((W2 & W).sum()/W.sum()), 3)
    W3 = S.lattice(S.variant(l, 'sw_off'), st)[1] == 17; s['sw'] = round(float((W3 & W).sum()/W.sum()), 3)
    lw = s['Lw']
    sc = float(np.exp(-0.5*s['idle']))*(1.15 - s['ms'])*(1.15 - s['sw'])*min(s['d'], 9)**2/16*np.log1p(s['W']) \
        * (1.0 if 0.2 <= lw <= float(os.environ.get('LWT', 0.4)) else max(0.02, 1 - 12*min(abs(lw - 0.2), abs(lw - float(os.environ.get('LWT', 0.4))))))
    return sc, s
best_sc, best_s = ev(l0); best = l0; print('start', round(best_sc, 4), best_s, flush=True); t0 = time.time()
while time.time() - t0 < secs:
    l = copy.deepcopy(best); k = r.integers(2 if os.environ.get('NOHOLE') else 0, 9); h = l['tess']['hole']
    if k == 0: h[0] = jit(h[0], 12)
    elif k == 1: h[0] = jit(h[0], 35)
    elif k == 2: l['wind'][0]['p'] = jit(l['wind'][0]['p'], 15)
    elif k == 3: l['wind'][0]['ang'] = round(l['wind'][0]['ang'] + float(r.normal(0, 8)), 2)
    elif k == 4: l['pulsar'][0]['p'] = jit(l['pulsar'][0]['p'], 12)
    elif k == 5: l['pulsar'][0]['phase'] = round(float(r.uniform(0, 2)), 3)
    elif k == 6: t = l['turret'][int(r.integers(0, 2))]; t['phase'] = round(float(r.uniform(0, 4)), 3)
    elif k == 7: t = l['turret'][int(r.integers(0, 2))]; t['aim'] = round(t['aim'] + float(r.normal(0, 5)), 2)
    else: l['v0'] = (round(l['v0'][0] + float(r.normal(0, 5)), 2), l['v0'][1])
    sc, s = ev(l)
    if sc > best_sc:
        best_sc, best_s, best = sc, s, l; print(round(time.time() - t0), round(sc, 4), s, flush=True); json.dump(l, open(out, 'w'), default=float)
print('done', best_s)
