# T113 Stage 63 배치 생성(sim28): 출발(행성 M 영향권 안에서 휘며) → 기준 길 위 바람 띠 → 봉인탄 길이 밀기 구간 근처를 가로지름 →
#  띠 뒤 길을 레이저 빔이 가로지름(빔 문) → Goal 칸. 포대 둘 다 주기 240. t112g의 cover·hits·at_L(포대 위상을 L마다 옮김)을 쓴다.
#  칸 조건: 방치·꾹·톡 WIN 0 · A 띠 하나 · 출발 창 60~WLMAX · 레이저 무효·봉인 무효 각각 창 + GAIN 또는 WIN ×RAT ·
#  둘 중 하나는 창 또는 WIN ×SC(지름길) · 띠 끔 WIN ≤ WOFF × 기본 · 행성 몸체 + CLEAR 밖 · 중력 끔 ≤ 25% · 정밀 Goal 재검.
#  사용: python t113g.py <seed> <초>  → 줄마다 ('EXACT', 창, 레이저무효창, 봉인무효창, WIN, 레이저무효WIN, 봉인무효WIN, 띠끔WIN, A띠, nmin, 꾹비, x, y) + 배치 json.
import os, sys, json, time, numpy as np
import sim28 as S
from t111g import with_item, circ, bands, seg_clear
from t112g import at_L, cover, hits, grid, Ls, As, AST, AMIN, AW, AWMAX, WLMAX, GAIN, RAT, MAXF, STEPL, NX, NY, C
PER = 240
SC = float(os.environ.get('SC', 2.0)); WOFF = float(os.environ.get('WOFF', 0.5)); HOLD = float(os.environ.get('HOLD', 1.0))


STAT = {}


def _st(k):
    STAT[k] = STAT.get(k, 0) + 1
    return []


def score(lay):
    nf = int(round(lay['fuel']*60)); Ns, AA, NN = grid(nf); sh = (len(Ls), len(As), len(Ns))
    M = cover(lay, AA, NN, clear=True).reshape(*sh, -1)
    M0 = cover(lay, AA, NN).reshape(*sh, -1)
    bad0 = M0[:, :, 0].any((0, 1)) | M0[:, 0, -1].any(0) | M0[:, :, 1].any((0, 1))
    cand = M.any((0, 1, 2)) & ~bad0
    nm_ = M.reshape(len(Ls)*len(AA), -1).sum(0); n0_ = M0.reshape(len(Ls)*len(AA), -1).sum(0); cand &= n0_ <= 1.3*nm_
    if not cand.any(): return _st('r1')
    win = M.any((1, 2))
    wl = np.array([circ(win[:, c]) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    if cand.any(): _st('wl_big' if wl[cand].min() > WLMAX else ('wl_small' if wl[cand].max() < 60 else 'wl_ok'))
    cand &= (wl >= 60) & (wl <= WLMAX)
    if not cand.any(): return _st('r2')
    nw = cover(lay, AA, NN, wind_on=False).reshape(len(Ls)*len(AA), -1).sum(0)
    cand &= nw <= WOFF*nm_
    if not cand.any(): return _st('r3')
    res = {}
    for k in (0, 1):
        Mx = cover(with_item(lay, 'turret', k, 'ability_off'), AA, NN).reshape(*sh, -1)
        wx = np.array([circ(Mx[:, :, :, c].any((1, 2))) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
        nx = Mx.reshape(len(Ls)*len(AA), -1).sum(0)
        cand &= (wx >= wl + GAIN) | (nx >= RAT*np.maximum(nm_, 1))
        res[k] = (wx, nx)
        if not cand.any(): return _st('r4')
    base = np.maximum(nm_, 1)
    sc_ok = np.zeros_like(cand)
    for k in (0, 1):
        wx, nx = res[k]; sc_ok |= (wx >= SC*wl) | (nx >= SC*base)
    cand &= sc_ok
    if not cand.any(): return _st('r5')
    Mg = cover(lay, AA, NN, grav=False).reshape(len(Ls)*len(AA), -1).sum(0)
    out = []
    for c in np.where(cand)[0]:
        x, y = (c % NX)*C + C//2, (c//NX)*C + C//2
        if not (70 < x < 1080 and 70 < y < 580) or (x < 380 and y < 140): continue
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']): continue
        if any(np.hypot(x - t['p'][0], y - t['p'][1]) < 70 for t in lay['turret']): continue
        if np.hypot(x - lay['ship'][0], y - lay['ship'][1]) < 180: continue
        if Mg[c] > 0.25*nm_[c]: continue
        W = M[..., c]
        b = bands(As[W.any((0, 2))], AST)
        if len(b) != 1 or b[0][0] < AMIN: continue
        a0, a1 = b[0]
        if a1 - a0 < AW or a1 - a0 > AWMAX: continue
        sc = min(a1 - a0, 40)*2 + min(wl[c], 150)/3 + (1 - nw[c]/base[c])*30 \
            + sum(min(res[k][0][c] - wl[c], 100)/3 + min(res[k][1][c]/base[c] - 1, 1.5)*15 for k in (0, 1))
        out.append((round(float(sc)), x, y))
    out.sort(key=lambda r: -r[0]); out = out[:4]
    if not out: return _st('r6')
    goals = [(r[1], r[2]) for r in out]
    H = hits(lay, Ls, AA, NN, goals).reshape(len(goals), *sh)
    Ht = hits(with_item(lay, 'turret', 0, 'ability_off'), Ls, AA, NN, goals).reshape(H.shape)
    Hs = hits(with_item(lay, 'turret', 1, 'ability_off'), Ls, AA, NN, goals).reshape(H.shape)
    Hw = hits(lay, Ls, AA, NN, goals, wind_on=False).reshape(H.shape)
    ex = []
    for g, r in enumerate(out):
        W = H[g]
        if not W.any() or W[:, :, 0].any() or W[:, 0, -1].any() or W[:, :, 1].any(): continue
        wl = circ(W.any((1, 2)))*STEPL; wt = circ(Ht[g].any((1, 2)))*STEPL; ws = circ(Hs[g].any((1, 2)))*STEPL
        n, nt, ns, nw_ = int(W.sum()), int(Ht[g].sum()), int(Hs[g].sum()), int(Hw[g].sum())
        b = bands(As[W.any((0, 2))], AST)
        if not (60 <= wl <= WLMAX) or len(b) != 1 or nw_ > WOFF*n: continue
        if not ((wt >= wl + GAIN or nt >= RAT*n) and (ws >= wl + GAIN or ns >= RAT*n)): continue
        if not (wt >= SC*wl or nt >= SC*n or ws >= SC*wl or ns >= SC*n): continue
        nmin = int(min(Ns[W[:, i].any(0)].min() for i in range(len(As)) if W[:, i].any()))
        hr = W[:, :, -1].sum()/max(W.any(2).sum(), 1)
        if hr > HOLD: continue
        ex.append(('EXACT', wl, wt, ws, n, nt, ns, nw_, b[0], nmin, round(float(hr), 2), r[1], r[2]))
    return ex


def trace(lay, a, n):
    o = S.run(lay, [a], [a + n], L=0, maxf=MAXF, trace=True)
    P = np.array([(t_[0][0], t_[1][0]) for t_ in o['tr']])
    end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(P)
    return P, min(end, len(P))


def tdir(P, j):
    tv = P[j + 1] - P[j - 1]; return tv/(np.hypot(*tv) + 1e-9)


def rect_dist(q, w):
    a_ = np.radians(w['ang']); ca, sa = np.cos(a_), np.sin(a_); r = np.asarray(q, float) - np.asarray(w['p'], float)
    lx, ly = r[0]*ca + r[1]*sa, -r[0]*sa + r[1]*ca
    dx = max(abs(lx) - w['size'][0]/2, 0); dy = max(abs(ly) - w['size'][1]/2, 0); return np.hypot(dx, dy)


def turret_line(rng, P, j, kind, planets, ship, head_on):
    q = P[j]; tv = tdir(P, j)
    if not (80 < q[0] < 1070 and 80 < q[1] < 570): return None
    if head_on:
        ang = np.arctan2(-tv[1], -tv[0]) + rng.choice([-1, 1])*float(rng.uniform(0, np.pi/2))
    else:
        ang = np.arctan2(tv[1], tv[0]) + rng.choice([-1, 1])*(np.pi/2 + rng.uniform(-0.6, 0.6))
    bd = np.array([np.cos(ang), np.sin(ang)])
    d0 = float(rng.uniform(110, 280)); tp = q - bd*d0
    if not (40 < tp[0] < 1110 and 40 < tp[1] < 608): return None
    reach = d0 + float(rng.uniform(80, 260))
    if kind == 'shell': reach = min(reach, 18 + 260*(PER - 30)/60 - 5)
    if not seg_clear(tp, tp + bd*reach, planets): return None
    if any(np.hypot(*(tp - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 40 for p in planets): return None
    if np.hypot(*(tp - np.asarray(ship))) < 60: return None
    return dict(p=[round(tp[0]), round(tp[1])], kind=kind, aim=round(float(np.degrees(ang)), 1), reach=round(reach), period=PER,
                phase=round(float(rng.integers(0, PER))/60, 4))


def gen(rng):
    cp = 1; bp, Rp, st = S.PLANET[cp][:3]
    pp = rng.uniform([300, 180], [850, 470])
    r0 = rng.uniform(bp + 50, Rp*0.95); th = rng.uniform(0, 2*np.pi)
    sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)])
    if not (60 < sx < 1090 and 60 < sy < 590) or (sx < 380 and sy < 140): return None
    vc = np.sqrt(st/r0); spd = vc*rng.uniform(0.7, 1.2); dirn = rng.choice([-1, 1]); tilt = rng.uniform(-0.5, 0.3)
    t = np.array([-np.sin(th), np.cos(th)])*dirn; rad = np.array([np.cos(th), np.sin(th)])
    v = (t*np.cos(tilt) + rad*np.sin(tilt))*spd
    fuel = float(rng.choice([0.75, 1.0, 1.25])); nf = int(round(fuel*60))
    lay = dict(fuel=fuel, ship=[round(sx), round(sy)], v0=[round(v[0]), round(v[1])], planets=[dict(cls=cp, p=[round(pp[0]), round(pp[1])])], G=None, star=None)
    a = int(rng.integers(AMIN, 80)); n = int(rng.choice([nf, nf*2//3]))
    P, end = trace(lay, a, n)
    # 바람 띠: 기준 길 위 한 점(밀기 앞 ~ 밀기 뒤)에서 길 방향 ±0.5 rad, 길이 160~300 · 폭 100~170
    j = int(rng.integers(max(a - 40, 2), a + n + 50))
    if j + 2 >= end: return None
    tv = tdir(P, j); ang = float(np.degrees(np.arctan2(tv[1], tv[0]) + rng.uniform(-0.5, 0.5)))
    wl_, ww = float(rng.uniform(160, 300)), float(rng.uniform(100, 170))
    c = P[j] + tv*wl_*float(rng.uniform(0.1, 0.4))
    w = dict(p=[round(c[0]), round(c[1])], size=[round(wl_), round(ww)], ang=round(ang))
    if not (60 < c[0] < 1090 and 60 < c[1] < 590): return None
    if rect_dist(pp, w) < bp + 30 or rect_dist(lay['ship'], w) < 10: return None
    lay['wind'] = [w]
    P, end = trace(lay, a, n)
    # 레이저(빔 문): 띠 뒤 길 / 봉인탄: 밀기 구간 근처
    j2 = int(rng.integers(a + n//2, a + n + 140))
    if j2 + 2 >= end: return None
    tl = turret_line(rng, P, j2, 'laser', lay['planets'], lay['ship'], False)
    j1 = int(rng.integers(max(a - 40, 2), a + n + 30))
    if tl is None or j1 + 2 >= end: return None
    ts = turret_line(rng, P, j1, 'shell', lay['planets'], lay['ship'], True)
    if ts is None or np.hypot(tl['p'][0] - ts['p'][0], tl['p'][1] - ts['p'][1]) < 80: return None
    if rect_dist(tl['p'], w) < 20 or rect_dist(ts['p'], w) < 20: return None
    lay['turret'] = [tl, ts]
    # 방치는 실패해야 한다(행성 M 둘레를 끝없이 도는 배치를 버림): 모든 L에서 MAXF 안에 실패
    for L in Ls[::3]:
        o = S.run(at_L(lay, int(L)), [0], [0], L=0, maxf=MAXF, shift=int(L))
        if int(o['res'][0]) in (0, 1): return None
    return lay


def main():
    m = sys.argv[1].startswith('m'); rng = np.random.default_rng(int(sys.argv[1].lstrip('m'))); secs = float(sys.argv[2]); t0 = time.time(); k = 0
    base = json.load(open(sys.argv[3], encoding='utf-8')) if m else None
    while time.time() - t0 < secs:
        lay = mutate(rng, base) if m else gen(rng)
        if lay is None: continue
        k += 1; cs = score(lay)
        if cs: print(cs, json.dumps(lay), flush=True)
    print('n', k, 'time', round(time.time() - t0, 1), STAT)


def mutate(rng, base):
    # 후보 둘레 작은 변형(포대·띠만): python t113g.py m<seed> <초> <배치 json 파일>
    lay = json.loads(json.dumps(base)); tu = lay['turret']; w = lay['wind'][0]
    for t in tu:
        if rng.random() < 0.6:
            t['p'] = [t['p'][0] + int(rng.integers(-60, 61)), t['p'][1] + int(rng.integers(-60, 61))]
            t['aim'] = round(t['aim'] + float(rng.uniform(-15, 15)), 1); t['reach'] = int(t['reach'] + rng.integers(-60, 61))
        if rng.random() < 0.4: t['phase'] = round(float(rng.integers(0, PER))/60, 4)
        if t['kind'] == 'shell': t['reach'] = min(t['reach'], int(18 + 260*(PER - 30)/60 - 5))
        bd = np.array([np.cos(np.radians(t['aim'])), np.sin(np.radians(t['aim']))]); tp = np.asarray(t['p'], float)
        if not seg_clear(tp, tp + bd*t['reach'], lay['planets']) or not (40 < tp[0] < 1110 and 40 < tp[1] < 608): return None
    if rng.random() < 0.5:
        w['p'] = [w['p'][0] + int(rng.integers(-30, 31)), w['p'][1] + int(rng.integers(-30, 31))]
        w['size'] = [w['size'][0] + int(rng.integers(-30, 31)), w['size'][1] + int(rng.integers(-20, 21))]; w['ang'] = int(w['ang'] + rng.integers(-10, 11))
    pp = lay['planets'][0]['p']
    if rect_dist(pp, w) < S.PLANET[1][0] + 30: return None
    for L in Ls[::3]:
        o = S.run(at_L(lay, int(L)), [0], [0], L=0, maxf=MAXF, shift=int(L))
        if int(o['res'][0]) in (0, 1): return None
    return lay


if __name__ == '__main__':
    main()
