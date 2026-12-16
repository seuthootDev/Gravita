# T137b Stage 102 생성기(t137a_g.py 틀): 펄서 꺼짐 출발 → 화염(원본)·액체질소 "김 문" 안 밀기 하나 [L+A, L+A+N) → 지자기 폭풍(색 = 돌림 방향) → 웜홀 → 행성 L → Goal
# python t137b_g.py <seed> <secs> → t137b_g_<seed>.json  (sim34, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, numpy as np, sim34
from scipy.ndimage import distance_transform_edt
W_, H_ = 1440, 756
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def per(l): pu = l['pulsar'][0]; return int(round(pu['on']*60)) + int(round(pu['off']*60))
def nmax(l): return int(np.ceil(l['fuel']*60*2.2))
def tr(l, L, A, N, maxf=1500, **kw):
    q = sim34.run(l, [L + A], [L + A + N], L=L, maxf=L + maxf, trace=True, **kw); return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
KEYS = (('res', np.int8, 'res'), ('used', float, 'used'), ('steam', np.int16, 'steam_f'), ('frost', np.int16, 'frost_f'), ('geo', np.int16, 'geo_f'),
        ('wp', bool, 'warped'), ('got', bool, 'got'), ('fr', np.int32, 'fr'), ('heat', float, 'peak_heat'))
def lattice(l, st=(4, 6, 2), A=(0, 300), **kw):
    P = per(l); LS = np.arange(0, P, st[0]); AS = np.arange(A[0], A[1], st[1]); NS = np.arange(0, nmax(l) + 1, st[2])
    a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel(); sh = (len(LS), len(AS), len(NS))
    out = {k: np.zeros(sh, t) for k, t, _ in KEYS}
    for i, L in enumerate(LS):
        q = sim34.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + 1500, **kw)
        for k, t, s in KEYS: out[k][i] = np.asarray(q[s]).reshape(sh[1:])
    return (LS, AS, NS), out
def depth(M, st):
    if not M.any(): return 0.0
    M = np.pad(M, ((0, 0), (0, 0), (0, 1)))  # 탱크 끝 = 벽
    return float(distance_transform_edt(M, sampling=st).max())
def variant(l, what):
    q = copy.deepcopy(l)
    if what == 'ln2_off': [p.update(item='ability_off') for p in q['planets'] if p.get('strong')]
    elif what == 'ln2_ice': [p.pop('strong') for p in q['planets'] if p.get('strong')]
    elif what == 'no_ln2': q['planets'] = [p for p in q['planets'] if not p.get('strong')]
    elif what == 'no_fire': q['planets'] = [p for p in q['planets'] if p.get('ab') != 'fire']
    elif what == 'pulsar_off': q['pulsar'] = [dict(q['pulsar'][0], item='gravity_off')]
    elif what == 'geo_off': q['geo'] = [dict(q['geo'][0], item='ability_off')]
    elif what == 'no_worm': q['worm'] = []
    elif what == 'no_L': q['planets'] = [p for p in q['planets'] if p.get('ab')]
    elif what == 'L_down': [p.update(item='gravity_down') for p in q['planets'] if not p.get('ab')]
    return q
ZB = {0: 40.0, 1: 50.0, 2: 62.0}
def zone(p): return (ZB[p['cls']] + (80.0 if p['ab'] == 'fire' else 60.0))*(1.3 if p.get('strong') else 1.0)
def in_steam(l, xy):  # 화염 영역 ∩ 액체질소 영역(김) 안인가 — 프레임별
    pf = [p for p in l['planets'] if p.get('ab') == 'fire'][0]; pi = [p for p in l['planets'] if p.get('strong')][0]
    return (np.hypot(*(xy - np.array(pf['p'])).T) < zone(pf)) & (np.hypot(*(xy - np.array(pi['p'])).T) < zone(pi))
def steam_start(l, ax, maxA):  # (L, A): 밀기 시작 자리가 김 안(방치 궤적 = 밀기 전 궤적)
    LS, AS, _ = ax; M = np.zeros((len(LS), len(AS)), bool)
    for i, L in enumerate(LS):
        q, xy = tr(l, int(L), 0, 0, maxf=maxA + 2); ins = in_steam(l, xy); A_ = np.minimum(AS, len(ins) - 1); M[i] = ins[A_] & (AS < len(ins))
    return M
def idle_any(l, step=1):
    P = per(l); Ls = np.arange(0, P, step)
    return any(sim34.run(l, [L], [L], L=int(L), maxf=int(L) + 1500)['res'][0] == 1 for L in Ls)
def evals(l, st=(3, 4, 2)):
    if idle_any(l, 2): return None
    ax, o = lattice(l, st); W = o['res'] == 1
    if W.sum() < 30: return None
    G = W & ~W[..., :1] & ~W[..., -1:]  # 방치·꾹이 이기는 (L,A) 칸 뺌
    good = G & (o['steam'] > 0) & (o['frost'] <= 12) & (o['geo'] > 0) & o['wp']  # 서리 없이 김 길로, 폭풍에 돌려 웜홀로
    s = dict(W=int(W.sum()), G=int(good.sum()))
    s['Lw'] = round(float(good.any(axis=(1, 2)).mean()), 3); s['hold'] = round(float(W[..., -1].sum()/max(W.sum(), 1)), 3)
    s['gf'] = round(float(good.sum()/W.sum()), 3); s['fuel_ok'] = round(float((good & (o['used'] <= 0.9)).sum()/max(good.sum(), 1)), 3)
    s['byp'] = round(float((G & (~o['wp'] | (o['geo'] == 0))).sum()/max(G.sum(), 1)), 3)  # 웜홀·폭풍 건너뛴 승리
    s['d'] = round(depth(good, st), 1)
    if s['d'] >= float(os.environ.get('DMIN', 3)):
        q = variant(l, 'ln2_off')
        if idle_any(q, 4): s['lav'] = 0.0; s['lkeep'] = 0.0  # 지름길이 방치 WIN
        else:
            W2 = lattice(q, st)[1]['res'] == 1
            s['lav'] = round(float((W2 & ~W).sum()/max(good.sum(), 1)), 3); s['lkeep'] = round(float((W2 & good).sum()/max(good.sum(), 1)), 3)
        W3 = lattice(variant(l, 'geo_off'), st)[1]['res'] == 1; s['gkeep'] = round(float((W3 & good).sum()/max(good.sum(), 1)), 3)
    else: s['lav'] = 0.0; s['lkeep'] = 1.0; s['gkeep'] = 1.0
    s['score'] = max(0.05, min(1.0, s['lav']/0.3)) * max(0.3, s['lkeep']) * (1.2 - s['gkeep']) * s['d'] * np.log1p(s['G']) \
        * max(0.05, 1 - float(os.environ.get('LWK', 5))*max(0, s['Lw'] - 0.4)) * min(1.0, s['Lw']/0.15) * (0.2 + s['gf']) * float(np.exp(-float(os.environ.get('BYPK', 10))*s['byp'])) * s['fuel_ok'] * (1 - s['hold'])
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def gen(r):
    y0 = U(r, 280, 480); v = U(r, 150, 240); Fu = round(U(r, 0.35, 0.9), 2)
    l = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, W_, H_), fuel=Fu, margin=160.0, vmax=600.0, planets=[], geo=[], worm=[])
    on = round(U(r, 0.9, 1.4), 2); off = round(U(r, 0.9, 1.4), 2); ph = round(U(r, 0, on + off), 2)
    l['pulsar'] = [dict(p=(U(r, 230, 430), y0 + (1 if r.random() < .5 else -1)*U(r, 190, 300)), on=on, off=off, phase=ph)]
    if not inside(l['pulsar'][0]['p'], 30): F(0); return None
    P = per(l); L0 = int((round(on*60) - round(ph*60)) % P)  # 꺼짐 시작
    q, xy = tr(l, L0, 0, 0, maxf=700)
    ks = [k for k in range(len(xy)) if 430 < xy[k][0] < 720 and inside(xy[k], 100)]
    if not ks: F(1); return None
    k = ks[r.integers(len(ks))]; c = xy[k]; d = xy[min(k + 1, len(xy) - 1)] - xy[k - 1]; d = d/np.hypot(*d)
    # 김 문: 화염(원본)·액체질소를 길 양쪽에, 두 영역이 길 위에서 폭 w만큼 겹침
    cf = int(r.integers(0, 2)); ci = int(r.integers(0, 2)); pf = dict(cls=cf, ab='fire'); pi = dict(cls=ci, ab='ice', strong=True)
    rF, rI = zone(pf), zone(pi); w = U(r, 22, 60); th = U(r, -0.2, 0.2); nrm = np.array([-d[1], d[0]]); ax_ = nrm*np.cos(th) + d*np.sin(th)
    sg = 1 if r.random() < .5 else -1; m = c + ax_*U(r, -0.35*w, 0.35*w)
    pF = m + sg*ax_*(rF - w/2); pI = m - sg*ax_*(rI - w/2)
    if not (inside(pF, 60) and inside(pI, 60)): F(2); return None
    pf['p'] = (float(pF[0]), float(pF[1])); pi['p'] = (float(pI[0]), float(pI[1])); l['planets'] += [pf, pi]
    nm = nmax(l)
    for _t in range(30):
        A = int(r.integers(0, k + 20)); N = int(r.integers(8, nm - 6))
        q, xy = tr(l, L0, A, N, maxf=1200)
        if q['steam_f'][0] > 0 and q['frost_f'][0] <= 12 and (q['res'][0] == 0 or len(xy) > A + N + 120): break
    else: F(3); return None
    ks = [j for j in range(A + N + 10, len(xy)) if inside(xy[j], 140) and min(np.hypot(*(xy[j] - pF)), np.hypot(*(xy[j] - pI))) > 200]
    if not ks: F(4); return None
    j = ks[r.integers(min(len(ks), 80))]; gr = U(r, 80, 140); pG, _ = perp_pt(xy, j, U(r, -gr*0.5, gr*0.5))
    l['geo'].append(dict(p=(float(pG[0]), float(pG[1])), r=round(gr, 1), flip=round(U(r, 1.0, 1.8), 2), phase=round(U(r, 0, 3.6), 2)))
    q, xy = tr(l, L0, A, N, maxf=1500)
    if q['geo_f'][0] < 10 or pG[0] < max(pF[0], pI[0]) + 60: F(5); return None
    ks = [m2 for m2 in range(j + 40, len(xy)) if inside(xy[m2], 90) and np.hypot(*(xy[m2] - pG)) > gr + 40]
    if not ks: F(6); return None
    m2 = ks[r.integers(min(len(ks), 90))]; W1 = xy[m2]
    if W1[0] < pG[0] - 40: F(6); return None
    W2 = np.array([U(r, 300, 1250), U(r, 110, 646)])
    if np.hypot(*(W2 - W1)) < 350 or min(np.hypot(*(W2 - np.array(p['p']))) for p in l['planets']) < 220 or np.hypot(*(W2 - pG)) < gr + 80: F(7); return None
    l['worm'] = [dict(p=(float(W1[0]), float(W1[1])), partner=1, off=(0.0, 0.0)), dict(p=(float(W2[0]), float(W2[1])), partner=0, off=(0.0, 0.0))]
    q, xy = tr(l, L0, A, N, maxf=1500)
    if not q['warped'][0]: F(8); return None
    w0 = int(np.argmin(np.hypot(*(xy - W2).T)))
    ks = [m3 for m3 in range(w0 + 25, len(xy)) if inside(xy[m3], 110) and np.hypot(*(xy[m3] - W2)) > 120]
    if not ks: F(9); return None
    m3 = ks[r.integers(min(len(ks), 80))]; pL, _ = perp_pt(xy, m3, (1 if r.random() < .5 else -1)*U(r, 120, 180))
    if not inside(pL, 90) or min(np.hypot(*(pL - np.array(p['p']))) for p in l['planets']) < 260 or np.hypot(*(pL - W2)) < 140 or np.hypot(*(pL - W1)) < 140: F(10); return None
    l['planets'].append(dict(p=(float(pL[0]), float(pL[1])), cls=2))
    q, xy = tr(l, L0, A, N, maxf=1500)
    nb = int(np.argmin(np.hypot(*(xy - pL).T)))
    ks = [g for g in range(nb + 20, len(xy)) if inside(xy[g], 60)]
    if len(ks) < 10: F(11); return None
    g = ks[r.integers(min(len(ks), 120))]; l['G'] = (float(xy[g][0]), float(xy[g][1]))
    objs = [np.array(p['p']) for p in l['planets']] + [W1, W2, pG]
    if min(np.hypot(*(np.array(l['G']) - o_)) for o_ in objs) < 110: F(12); return None
    return l
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, ev=0)
    while time.time() - t0 < secs:
        st['tries'] += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; s = evals(l)
        if not s: continue
        st['ev'] += 1
        if s['score'] > 0:
            print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't137b_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
