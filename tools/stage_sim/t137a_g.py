# T137a 2차(문 생성기, t137a_s.py 첫 단계만 바뀜): 레이저 박자 출발 → 화염 S(원본) → 용암 곁 밀기 하나 [L+A, L+A+N) → 가속 반사판 → 블랙홀 → 행성 M → Goal
# python t137a_s.py <seed> <secs> → t137a_s_<seed>.json  (sim34, NUMBA_NUM_THREADS=12)
import sys, json, time, copy, numpy as np, sim34
from scipy.ndimage import distance_transform_edt
W_, H_ = 1440, 756
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def per(l): return int(l['turret'][0]['period'])
def nmax(l): return int(np.ceil(l['fuel']*60*2.2))
def tr(l, L, A, N, maxf=1500, **kw):
    q = sim34.run(l, [L + A], [L + A + N], L=L, maxf=L + maxf, trace=True, **kw); return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
def lattice(l, st=(4, 6, 2), A=(0, 420), **kw):
    P = per(l); LS = np.arange(0, P, st[0]); AS = np.arange(A[0], A[1], st[1]); NS = np.arange(0, nmax(l) + 1, st[2])
    a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel(); sh = (len(LS), len(AS), len(NS))
    out = {k: np.zeros(sh, t) for k, t in (('res', np.int8), ('used', float), ('heat', float), ('bo', np.int16), ('got', bool), ('fr', np.int32))}
    for i, L in enumerate(LS):
        q = sim34.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + 1500, **kw)
        out['res'][i] = q['res'].reshape(sh[1:]); out['used'][i] = q['used'].reshape(sh[1:]); out['heat'][i] = q['peak_heat'].reshape(sh[1:])
        out['bo'][i] = q['bounces'].reshape(sh[1:]); out['got'][i] = q['got'].reshape(sh[1:]); out['fr'][i] = q['fr'].reshape(sh[1:])
    return (LS, AS, NS), out
def depth(M, st):
    if not M.any(): return 0.0
    M = np.pad(M, ((0, 0), (0, 0), (0, 1)))  # 탱크 끝 = 벽
    return float(distance_transform_edt(M, sampling=st).max())
def variant(l, what):
    q = copy.deepcopy(l)
    if what == 'lava_off': [p.update(item='ability_off') for p in q['planets'] if p.get('strong')]
    elif what == 'lava_fire': [p.pop('strong') for p in q['planets'] if p.get('strong')]
    elif what == 'no_lava': q['planets'] = [p for p in q['planets'] if not p.get('strong')]
    elif what == 'no_fire': q['planets'] = [p for p in q['planets'] if not (p.get('ab') == 'fire' and not p.get('strong'))]
    elif what == 'plain_refl': [r.pop('boost') for r in q['refl']]
    elif what == 'no_refl': q['refl'] = []
    elif what == 'no_laser': q['turret'] = [dict(q['turret'][0], item='ability_off')]
    elif what == 'no_bh': q['bh'] = []
    elif what == 'no_M': q['planets'] = [p for p in q['planets'] if p.get('ab')]
    return q
ZB = {0: 40.0, 1: 50.0, 2: 62.0}
def heat_overlap(l):  # C13: 화염·용암 열 영역 겹침(mag_overlap.py와 같은 식)
    hs = [(np.array(p['p']), (ZB[p['cls']] + 80.0)*(1.3 if p.get('strong') else 1.0)) for p in l['planets'] if p.get('ab') == 'fire']
    return any(np.hypot(*(a[0] - b[0])) < a[1] + b[1] + 4 for i, a in enumerate(hs) for b in hs[i + 1:])
def overlap_px(l):
    hs = [(np.array(p['p']), (ZB[p['cls']] + 80.0)*(1.3 if p.get('strong') else 1.0)) for p in l['planets'] if p.get('ab') == 'fire']
    return max([0.0] + [a[1] + b[1] + 4 - np.hypot(*(a[0] - b[0])) for i, a in enumerate(hs) for b in hs[i + 1:]])
SOFT = False
def evals(l, st=(6, 8, 3)):
    ov = overlap_px(l)
    if ov > 0 and not SOFT: return None
    P = per(l)
    for L in range(0, P, 4):
        if sim34.run(l, [L], [L], L=L, maxf=L + 1500)['res'][0] == 1: return None  # 방치 WIN
    ax, o = lattice(l, st); W = o['res'] == 1
    if W.sum() < 30: return None
    G = W & ~W[..., :1] & ~W[..., -1:]  # 방치·꾹이 이기는 (L,A) 칸 뺌
    good = G & (o['heat'] > 0.35) & (o['bo'] > 0)  # 용암 열이 걸리고 반사판에 튕긴 승리
    s = dict(W=int(W.sum()), G=int(good.sum()))
    s['Lw'] = round(float(good.any(axis=(1, 2)).mean()), 3); s['hold'] = round(float(W[..., -1].sum()/max(W.sum(), 1)), 3)
    s['gf'] = round(float(good.sum()/W.sum()), 3); s['fuel_ok'] = round(float((good & (o['used'] <= 0.9)).sum()/max(good.sum(), 1)), 3)
    s['d'] = round(depth(good, st), 1)
    if s['d'] >= float(__import__('os').environ.get('DMIN', 6)):
        W2 = lattice(variant(l, 'lava_off'), st)[1]['res'] == 1
        s['lav'] = round(float((W2 & ~W).sum()/max(good.sum(), 1)), 3); s['lkeep'] = round(float((W2 & good).sum()/max(good.sum(), 1)), 3)
    else: s['lav'] = 0.0; s['lkeep'] = 1.0
    s['score'] = max(0.02, min(1.0, s['lav']/0.3)) * s['lkeep'] * s['d'] * np.log1p(s['G']) * max(0.05, 1 - float(__import__('os').environ.get('LWK', 5))*max(0, s['Lw'] - 0.4)) * (0.6 + s['gf']) * s['fuel_ok'] * (1 - s['hold'])
    s['ov'] = round(float(ov), 1); s['score'] *= float(np.exp(-ov/30))
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
FAIL = {}
def gen(r):
    y0 = U(r, 300, 460); v = U(r, 210, 270); F = round(U(r, 0.3, 0.8), 2)
    l = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, W_, H_), fuel=F, margin=160.0, vmax=600.0, planets=[], refl=[], bh=[])
    # 레이저: 출발점 뒤(x 40)에서 출발 길을 따라 앞으로 쏨 — 빔 안에 머무는 시간 T가 창을 정함(92 틀)
    T = U(r, 140, 190); reach = 50 + v*T/60
    l['turret'] = [dict(kind='laser', p=(40.0, y0), aim=0.0, reach=round(reach, 1), period=240, phase=round(U(r, 0, 4), 2), item='ability_off')]
    # 추천 A: 화염(원본)·용암 "문" — 출발 길을 사이에 두고 마주 봄, C13 영역이 맞닿게(겹침 없음)
    cls = int(r.integers(0, 2)); rl = (ZB[cls] + 80.0)*1.3; d = 120.0 + rl + 4 + U(r, 1, 20)
    cx = U(r, 430, 640); cy = y0 + U(r, -50, 50); th = U(r, -0.5, 0.5); sgn = 1 if r.random() < .5 else -1
    ax_ = np.array([np.sin(th), np.cos(th)])*sgn; st_ = U(r, -60, 60)  # 문 축(대략 위아래) · 화염을 앞뒤로 엇갈림
    pF = np.array([cx, cy]) + ax_*(d*120.0/(120.0 + rl)) + np.array([-st_, 0]); pV = pF - ax_*d
    pV = pF + (pV - pF)/np.hypot(*(pV - pF))*d
    l['planets'].append(dict(p=(float(pF[0]), float(pF[1])), cls=0, ab='fire'))
    l['planets'].append(dict(p=(float(pV[0]), float(pV[1])), cls=cls, ab='fire', strong=True))
    if not (inside(pF, 70) and inside(pV, 70)) or heat_overlap(l): FAIL[11] = FAIL.get(11,0)+1; return None
    q, xy = tr(l, 0, 0, 0, maxf=900)
    ks = [k for k in range(len(xy)) if np.hypot(*(xy[k] - pV)) < rl + 10]
    if not ks: FAIL[1] = FAIL.get(1,0)+1; return None
    k = ks[0]
    nm = nmax(l)
    for _t in range(20):
        A = int(r.integers(max(0, k - 120), k + 20)); N = int(r.integers(10, nm - 8))
        q, xy = tr(l, 0, A, N, maxf=1200)
        if q['res'][0] == 0 or len(xy) > A + N + 100: break
    else: FAIL[2] = FAIL.get(2,0)+1; return None
    ks = [j for j in range(A + N, len(xy)) if np.hypot(*(xy[j] - pV)) > 190 and xy[j][0] > pV[0] + 60 and inside(xy[j], 110)]
    if not ks: FAIL[3] = FAIL.get(3,0)+1; return None
    j = ks[r.integers(min(len(ks), 90))]; d = xy[min(j + 1, len(xy) - 1)] - xy[j - 1]; va = np.arctan2(d[1], d[0])
    ang = va + np.pi/2 + U(r, -0.7, 0.7)  # 판은 진행 방향에 거의 수직 → 크게 꺾임
    l['refl'].append(dict(p=(float(xy[j][0] + d[0]*2), float(xy[j][1] + d[1]*2)), ang=round(float(ang % np.pi), 3), len=round(U(r, 90, 130), 1), boost=True))
    q, xy = tr(l, 0, A, N, maxf=1500)
    if q['bounces'][0] == 0 or not (0.5 < q["peak_heat"][0] < 0.97): FAIL[4] = FAIL.get(4,0)+1; return None
    b0 = int(np.argmin(np.hypot(*(xy - np.array(l['refl'][0]['p'])).T)))
    ks = [m for m in range(b0 + 40, len(xy)) if inside(xy[m], 120) and np.hypot(*(xy[m] - pV)) > 260]
    if not ks: FAIL[5] = FAIL.get(5,0)+1; return None
    m = ks[r.integers(min(len(ks), 120))]; pB, _ = perp_pt(xy, m, (1 if r.random() < .5 else -1)*U(r, 110, 170))
    if not inside(pB, 80): FAIL[6] = FAIL.get(6,0)+1; return None
    l['bh'].append((float(pB[0]), float(pB[1])))
    q, xy = tr(l, 0, A, N, maxf=1500)
    ks = [m2 for m2 in range(m + 40, len(xy)) if inside(xy[m2], 120) and np.hypot(*(xy[m2] - pB)) > 240]
    if not ks: FAIL[7] = FAIL.get(7,0)+1; return None
    m2 = ks[r.integers(min(len(ks), 150))]; pM, _ = perp_pt(xy, m2, (1 if r.random() < .5 else -1)*U(r, 110, 170))
    if not inside(pM, 80) or np.hypot(*(pM - pB)) < 220 or np.hypot(*(pM - pV)) < 220: FAIL[8] = FAIL.get(8,0)+1; return None
    l['planets'].append(dict(p=(float(pM[0]), float(pM[1])), cls=1))
    q, xy = tr(l, 0, A, N, maxf=1500)
    nb = int(np.argmin(np.hypot(*(xy - pM).T)))
    ks = [g for g in range(nb + 20, len(xy)) if inside(xy[g], 60)]
    if len(ks) < 10: FAIL[9] = FAIL.get(9,0)+1; return None
    g = ks[r.integers(min(len(ks), 120))]; l['G'] = (float(xy[g][0]), float(xy[g][1]))
    if min(np.hypot(*(np.array(l['G']) - np.array(p))) for p in (pM, pB, pV)) < 110: FAIL[10] = FAIL.get(10,0)+1; return None
    l['turret'][0].pop('item'); return l
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, ev=0)
    while time.time() - t0 < secs:
        st['tries'] += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; s = evals(l)
        if not s: continue
        st['ev'] += 1
        if s['score'] > 0:
            print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't137a_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
