# T137h Stage 108 본 맵 2 생성기(sim35, t137d_g3 틀): 본 맵 1(t137h_l3.json)은 그대로, 오렌지 웜홀 짝(입구 = WE, 출구 W2)
#  → 가속 반사판 → 레이저 둘(꺾인 길을 가로지름) → Goal. 본 맵 2 요소는 본 맵 1 이긴 길(코어까지 표본)에서 떨어뜨림(본 맵 1 비트까지 같게).
# python t137h_g2.py <seed> <secs> → t137h_g2_<seed>.json
import sys, os, json, time, math, copy, numpy as np, sim35
from scipy.ndimage import distance_transform_edt
import t137h_g1 as G1
M1 = json.load(open(os.environ.get('M1', 't137h_l3.json'))); PER = 240
def main1(l=M1): return copy.deepcopy(l)
def corridor():
    l = main1(); pts = []; AS = np.arange(0, 105, 4); NS = np.arange(2, 35, 2); a, n = [g.ravel() for g in np.meshgrid(AS, NS, indexing='ij')]
    for L in range(0, PER, 6):
        o = sim35.run(l, L + a, L + a + n, L=L, maxf=L + 1300); k = np.flatnonzero(o['res'] == 17)
        for i in k[::9]:
            q = sim35.run(l, [L + a[i]], [L + a[i] + n[i]], L=L, maxf=int(o['core_f'][i]) + 1, trace=True)
            pts.append(np.array([[t[0][0], t[1][0]] for t in q['tr']])[::3])
    return np.concatenate(pts)
try: CORR = np.load('_t137h_corr.npy')
except FileNotFoundError: CORR = corridor(); np.save('_t137h_corr.npy', CORR)
def cd(p): return float(np.hypot(CORR[:, 0] - p[0], CORR[:, 1] - p[1]).min())
def U(r, a, b): return float(r.uniform(a, b))
def lay2(c, k=2):  # k = 고른 포인트(2 = 답 웜홀). 0·1 = 틀린 요소(나중에 t137h_wr)
    l = main1(); l.pop('tess', None); l.pop('WE', None); l.pop('sol', None)
    l['fuel'] = c['fuel']; l['turret'] = l['turret'] + [dict(t) for t in c['las']]; l['refl'] = [dict(c['rf'])]; l['G'] = tuple(c['G'])
    if k == 2: l['worm'] = [dict(p=tuple(c['WE']), partner=1, off=(0.0, 0.0)), dict(p=tuple(c['W2']), partner=0, off=(0.0, 0.0))]
    return l
def trc(l, L, A, N, maxf=1300):
    q = sim35.run(l, [L + A], [L + A + N], L=L, maxf=L + maxf, trace=True); return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
def beam_ok(t, dmin=70):
    a = math.radians(t['aim']); u = np.array([math.cos(a), math.sin(a)])
    return all(cd(np.array(t['p']) + u*s) >= dmin for s in np.arange(0, t['reach'] + 1, 15))
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def gen(r):
    c = dict(fuel=round(U(r, 0.35, 0.7), 2), las=[], G=(-999.0, -999.0))
    X0, X1 = [float(x) for x in os.environ.get('WEX', '560,860').split(',')]
    cand = CORR[(CORR[:, 0] > X0) & (CORR[:, 0] < X1)]; WE = cand[r.integers(len(cand))]; c['WE'] = (float(WE[0]), float(WE[1]))
    W2 = np.array([U(r, 120, 1480), U(r, 90, 670)])
    if cd(W2) < 200 or np.hypot(*(W2 - WE)) < 300: F(0); return None
    c['W2'] = (float(W2[0]), float(W2[1])); c['rf'] = dict(p=(-999.0, -999.0), ang=0.0, len=120.0, boost=True)
    A = int(r.integers(0, 90)); N = int(r.integers(4, int(c['fuel']*60)))
    q, xy = trc(lay2(c), 0, A, N, maxf=700); j = np.flatnonzero(np.hypot(*(xy - W2).T) < 3)
    if not len(j): F(1); return None
    w = int(j[0]); kr = w + int(r.integers(15, 60))
    if kr + 3 >= len(xy): F(1); return None
    rp = xy[kr]; d = xy[kr + 1] - xy[kr - 1]; a_in = math.atan2(d[1], d[0]); dev = math.radians(U(r, 40, 110))*(1 if r.random() < .5 else -1)
    if not G1.inside(rp, 80) or cd(rp) < 200: F(2); return None
    c['rf'] = dict(p=(float(rp[0]), float(rp[1])), ang=round(float(a_in + dev/2 + math.pi/2), 4), len=float(r.choice([100.0, 120.0, 140.0])), boost=True)
    q, xy = trc(lay2(c), 0, A, N, maxf=900)
    if q['bounces'][0] < 1: F(3); return None
    b = int(q['bounce_f'][0]) if 'bounce_f' in q else kr; b = min(max(b, kr), len(xy) - 3)
    for _ in range(2):
        k = int(r.integers(b + 8, b + 70))
        if k + 2 >= len(xy): F(4); return None
        t = G1.laser_on(dict(turret=c['las'] + M1['turret'], pulsar=M1['pulsar'], wind=M1['wind']), r, xy, k)
        if t is None or not beam_ok(t): F(4); return None
        c['las'].append(t)
    c['las'][1]['phase'] = round((c['las'][0]['phase'] + U(r, 0.4, 3.6)) % 4, 2)
    q, xy = trc(lay2(c), 0, A, N, maxf=1100)
    ks = [g for g in range(b + 40, min(len(xy), b + 150)) if G1.inside(xy[g], 70) and cd(xy[g]) >= 245]
    if not ks: F(5); return None
    c['G'] = tuple(float(x) for x in xy[ks[r.integers(len(ks))]]); c['sol'] = [A, N]
    l = lay2(c)
    for L in range(0, PER, 4):
        if sim35.run(l, [L], [L], L=L, maxf=L + 1500)['res'][0] == 1: F(6); return None
    return c
def lattice(l, st=(3, 4, 2), AM=150):
    LS = np.arange(0, PER, st[0]); AS = np.arange(0, AM, st[1]); NS = np.arange(0, int(l['fuel']*60) + 3, st[2])
    a, n = [g.ravel() for g in np.meshgrid(AS, NS, indexing='ij')]; sh = (len(LS), len(AS), len(NS)); R = np.zeros(sh, np.int8); B = np.zeros(sh, np.int16)
    for i, L in enumerate(LS):
        q = sim35.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + 1500); R[i] = q['res'].reshape(sh[1:]); B[i] = q['bounces'].reshape(sh[1:])
    return (LS, AS, NS), R, B
def evals(c, st=(3, 4, 2)):
    l = lay2(c); ax, R, B = lattice(l, st); W = R == 1
    if W[..., 0].any(): F('idle'); return None
    if W.sum() < 30: F('few'); return None
    s = dict(W=int(W.sum()), Lw=round(float(W.any(axis=(1, 2)).mean()), 3), hold=round(float(W[..., -1].sum()/W.sum()), 3),
             d=round(float(distance_transform_edt(np.pad(W, ((0, 0), (0, 0), (0, 1))), sampling=st).max()), 1), bnc=round(float((W & (B > 0)).sum()/W.sum()), 3))
    q = copy.deepcopy(l); q['refl'][0]['item'] = 'ability_off'; W2 = lattice(q, st)[1] == 1; s['rb'] = round(float((W2 & W).sum()/W.sum()), 3)
    lw = s['Lw']
    s['score'] = (1.15 - s['rb'])*s['bnc']*min(s['d'], 9)**2/16*np.log1p(s['W'])*(1 - s['hold']) \
        * (1.0 if 0.2 <= lw <= 0.38 else max(0.02, 1 - 8*min(abs(lw - 0.2), abs(lw - 0.38))))
    return s
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, ev=0)
    while time.time() - t0 < secs:
        st['tries'] += 1; c = gen(r)
        if not c: continue
        st['gen'] += 1; s = evals(c)
        if not s: continue
        st['ev'] += 1; print(s, flush=True); best.append((s, c)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't137h_g2_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
