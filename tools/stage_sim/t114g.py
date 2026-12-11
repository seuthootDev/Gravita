# T114 Stage 64 배치 생성(sim28): 출발(행성 M 영향권 안에서 휘며) → 자기장 행성 영역을 스침(들어가는 쪽이 꺾임을 정함) →
#  반사판에 튕김(손 뗀 때 = 속력·자리 → 반사 각) → 튕긴 뒤 길을 레이저 빔이 가로지름(빔 문) → Goal 칸. 포대 주기 240.
#  t113g 틀(t112g cover·hits·at_L). planets[0] = 행성 M, planets[1] = 자기장 행성(ab 'mag').
#  칸 조건: 방치·꾹·톡 WIN 0 · A 띠 하나 · 출발 창 60~WLMAX · 레이저 무효 창 + GAIN 또는 WIN ×RAT · 판 끔 WIN ≤ ROFF × 기본 ·
#  자기장 끔(ability_off) WIN ≤ MOFF × 기본 · 지름길 = 자기장 행성 약화(gravity_down) 창 또는 WIN ×SC · 행성 몸체 + CLEAR 밖 ·
#  중력 끔 ≤ 25% · 정밀 Goal 재검.
#  사용: python t114g.py <seed> <초>            → ('EXACT', 창, 레이저무효창, 약화창, WIN, 레이저무효WIN, 약화WIN, 판끔WIN, 자기장끔WIN, A띠, nmin, 꾹비, x, y) + json
#  env LASER = early(빔이 출발 직후 길 = 계획이 모여 있을 때) | late(튕긴 뒤) | mix | two(튕기기 전·뒤 둘 다 가로지름)
#        python t114g.py m<seed> <초> <json 파일> → 그 배치 둘레 작은 변형(판·포대·자기장 행성)
import os, sys, json, time, numpy as np
import sim28 as S
from t111g import with_item, circ, bands, seg_clear
from t112g import at_L, cover, hits, grid, Ls, As, AST, AMIN, AW, AWMAX, WLMAX, GAIN, RAT, MAXF, STEPL, NX, NY, C
from t113g import trace, tdir, turret_line
PER = 240
SC = float(os.environ.get('SC', 2.0)); ROFF = float(os.environ.get('ROFF', 0.5)); MOFF = float(os.environ.get('MOFF', 0.5))
HOLD = float(os.environ.get('HOLD', 1.0)); LASER = os.environ.get('LASER', 'mix')
STAT = {}


def _st(k):
    STAT[k] = STAT.get(k, 0) + 1
    return []


def n_of(M, nL, nA):
    return M.reshape(nL*nA, -1).sum(0)


def score(lay):
    nf = int(round(lay['fuel']*60)); Ns, AA, NN = grid(nf); sh = (len(Ls), len(As), len(Ns))
    M = cover(lay, AA, NN, clear=True).reshape(*sh, -1)
    M0 = cover(lay, AA, NN).reshape(*sh, -1)
    bad0 = M0[:, :, 0].any((0, 1)) | M0[:, 0, -1].any(0) | M0[:, :, 1].any((0, 1))
    cand = M.any((0, 1, 2)) & ~bad0
    nm_ = n_of(M, len(Ls), len(AA)); n0_ = n_of(M0, len(Ls), len(AA)); cand &= n0_ <= 1.3*nm_
    if not cand.any(): return _st('r1')
    win = M.any((1, 2))
    wl = np.array([circ(win[:, c]) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    if cand.any(): _st('wl_big' if wl[cand].min() > WLMAX else ('wl_small' if wl[cand].max() < 60 else 'wl_ok'))
    cand &= (wl >= 60) & (wl <= WLMAX)
    if not cand.any(): return _st('r2')
    base = np.maximum(nm_, 1)
    nr = n_of(cover(lay, AA, NN, refl_on=False), len(Ls), len(AA)); cand &= nr <= ROFF*base
    if not cand.any(): return _st('r3')
    nmg = n_of(cover(with_item(lay, 'planets', 1, 'ability_off'), AA, NN), len(Ls), len(AA)); cand &= nmg <= MOFF*base
    if not cand.any(): return _st('r3m')
    Mt = cover(with_item(lay, 'turret', 0, 'ability_off'), AA, NN).reshape(*sh, -1)
    wt = np.array([circ(Mt[:, :, :, c].any((1, 2))) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL; nt = n_of(Mt, len(Ls), len(AA))
    cand &= (wt >= wl + GAIN) | (nt >= RAT*base)
    if not cand.any(): return _st('r4')
    Md = cover(with_item(lay, 'planets', 1, 'gravity_down'), AA, NN).reshape(*sh, -1)
    wd = np.array([circ(Md[:, :, :, c].any((1, 2))) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL; nd = n_of(Md, len(Ls), len(AA))
    cand &= (wd >= SC*wl) | (nd >= SC*base)
    if not cand.any(): return _st('r5')
    Mg = n_of(cover(lay, AA, NN, grav=False), len(Ls), len(AA))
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
        if len(b) != 1 or b[0][0] < AMIN: _st('c_band'); continue
        a0, a1 = b[0]
        if a1 - a0 < AW or a1 - a0 > AWMAX: _st('c_aw'); continue
        sc = min(a1 - a0, 40)*2 + min(wl[c], 150)/3 + (1 - nr[c]/base[c])*20 + (1 - nmg[c]/base[c])*20 \
            + min(wt[c] - wl[c], 100)/3 + min(nd[c]/base[c] - 1, 2)*15
        out.append((round(float(sc)), x, y))
    out.sort(key=lambda r: -r[0]); out = out[:4]
    if not out: return _st('r6')
    goals = [(r[1], r[2]) for r in out]
    H = hits(lay, Ls, AA, NN, goals).reshape(len(goals), *sh)
    Ht = hits(with_item(lay, 'turret', 0, 'ability_off'), Ls, AA, NN, goals).reshape(H.shape)
    Hd = hits(with_item(lay, 'planets', 1, 'gravity_down'), Ls, AA, NN, goals).reshape(H.shape)
    Hm = hits(with_item(lay, 'planets', 1, 'ability_off'), Ls, AA, NN, goals).reshape(H.shape)
    Hr = hits(lay, Ls, AA, NN, goals, refl_on=False).reshape(H.shape)
    ex = []
    for g, r in enumerate(out):
        W = H[g]
        if not W.any() or W[:, :, 0].any() or W[:, 0, -1].any() or W[:, :, 1].any(): continue
        wl_ = circ(W.any((1, 2)))*STEPL; wt_ = circ(Ht[g].any((1, 2)))*STEPL; wd_ = circ(Hd[g].any((1, 2)))*STEPL
        n, nt_, nd_, nr_, nm2 = int(W.sum()), int(Ht[g].sum()), int(Hd[g].sum()), int(Hr[g].sum()), int(Hm[g].sum())
        b = bands(As[W.any((0, 2))], AST)
        if not (60 <= wl_ <= WLMAX) or len(b) != 1 or nr_ > ROFF*n or nm2 > MOFF*n: continue
        if not (wt_ >= wl_ + GAIN or nt_ >= RAT*n): continue
        if not (wd_ >= SC*wl_ or nd_ >= SC*n): continue
        nmin = int(min(Ns[W[:, i].any(0)].min() for i in range(len(As)) if W[:, i].any()))
        hr = W[:, :, -1].sum()/max(W.any(2).sum(), 1)
        if hr > HOLD: continue
        ex.append(('EXACT', wl_, wt_, wd_, n, nt_, nd_, nr_, nm2, b[0], nmin, round(float(hr), 2), r[1], r[2]))
    return ex


def idle_fails(lay):
    for L in Ls[::3]:
        o = S.run(at_L(lay, int(L)), [0], [0], L=0, maxf=MAXF, shift=int(L))
        if int(o['res'][0]) in (0, 1): return False
    return True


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
    a = int(rng.integers(AMIN, 70)); n = int(rng.choice([nf, nf*2//3]))
    P, end = trace(lay, a, n)
    # 자기장 행성(S 또는 M): 기준 길 위 한 점 옆, 길이 영역(몸체 + 90) 안을 스치게
    j = int(rng.integers(max(a, 2), a + n + 60))
    if j + 2 >= end: return None
    cm = int(rng.choice([0, 1])); bm = S.PLANET[cm][0]
    tv = tdir(P, j); nv = np.array([-tv[1], tv[0]])*rng.choice([-1, 1])
    mp = P[j] + nv*float(rng.uniform(bm + 30, bm + S.MAG_MARGIN - 20))
    if not (90 < mp[0] < 1060 and 90 < mp[1] < 560): return None
    if np.hypot(*(mp - pp)) < bp + bm + S.MAG_MARGIN + 30 or np.hypot(*(mp - np.array([sx, sy]))) < bm + S.MAG_MARGIN + 20: return None
    lay['planets'].append(dict(cls=cm, p=[round(mp[0]), round(mp[1])], ab='mag', spin=int(rng.choice([-1, 1]))))
    P, end = trace(lay, a, n)
    # 반사판: 자기장 뒤 길 위 한 점, 길 방향과 15~55° 기울어(튕기면 30~110° 꺾임), 길이 140~220
    k0 = int(np.argmin(np.hypot(P[:end, 0] - mp[0], P[:end, 1] - mp[1])))
    j2 = int(rng.integers(k0 + 15, k0 + 120))
    if j2 + 2 >= end: return None
    q = P[j2]; tv = tdir(P, j2)
    if not (90 < q[0] < 1060 and 90 < q[1] < 560): return None
    ang = float(np.arctan2(tv[1], tv[0]) + rng.choice([-1, 1])*rng.uniform(0.26, 0.96))
    rl = float(rng.choice([140, 180, 220]))
    if any(np.hypot(*(q - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + rl/2 + 25 for p in lay['planets']): return None
    lay['refl'] = [dict(p=[round(q[0]), round(q[1])], ang=round(ang, 3), len=rl)]
    o = S.run(lay, [a], [a + n], L=0, maxf=MAXF)
    if int(o['bounces'][0]) < 1: return None
    P, end = trace(lay, a, n)
    # 레이저(빔 문): 튕긴 뒤 길
    if LASER == 'two':  # 빔 한 줄이 튕기기 전·뒤 길을 둘 다 가로지름(나쁜 L 두 덩이, T111처럼)
        ja = int(rng.integers(4, max(j2 - 5, 6))); jb = int(rng.integers(j2 + 5, j2 + 110))
        if jb + 2 >= end: return None
        d = P[jb] - P[ja]; dl = float(np.hypot(*d))
        if dl < 70: return None
        bd = d/dl
        if rng.random() < 0.5: bd = -bd; near, far = P[jb], P[ja]
        else: near, far = P[ja], P[jb]
        tp = near - bd*float(rng.uniform(60, 200)); reach = float(np.hypot(*(far - tp))) + float(rng.uniform(40, 150))
        if not (40 < tp[0] < 1110 and 40 < tp[1] < 608) or not seg_clear(tp, tp + bd*reach, lay['planets']): return None
        if any(np.hypot(*(tp - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 40 for p in lay['planets']): return None
        if np.hypot(*(tp - np.asarray(lay['ship']))) < 60: return None
        tl = dict(p=[round(tp[0]), round(tp[1])], kind='laser', aim=round(float(np.degrees(np.arctan2(bd[1], bd[0]))), 1), reach=round(reach),
                  period=PER, phase=round(float(rng.integers(0, PER))/60, 4))
        j3 = None
    early = LASER == 'early' or (LASER == 'mix' and rng.random() < 0.5)
    if LASER != 'two':
        j3 = int(rng.integers(4, max(a + n//2, 6))) if early else int(rng.integers(j2 + 10, j2 + 120))
        if j3 + 2 >= end: return None
        tl = turret_line(rng, P, j3, 'laser', lay['planets'], lay['ship'], False)
    if tl is None: return None
    rp = np.asarray(lay['refl'][0]['p'], float)
    if np.hypot(tl['p'][0] - rp[0], tl['p'][1] - rp[1]) < rl/2 + 40: return None
    lay['turret'] = [tl]
    if not idle_fails(lay): return None
    return lay


def mutate(rng, base):
    lay = json.loads(json.dumps(base)); t = lay['turret'][0]; r = lay['refl'][0]; mg = lay['planets'][1]
    if rng.random() < 0.5:
        t['p'] = [t['p'][0] + int(rng.integers(-50, 51)), t['p'][1] + int(rng.integers(-50, 51))]
        t['aim'] = round(t['aim'] + float(rng.uniform(-12, 12)), 1); t['reach'] = int(t['reach'] + rng.integers(-50, 51))
    if rng.random() < 0.4: t['phase'] = round(float(rng.integers(0, PER))/60, 4)
    if rng.random() < 0.5:
        r['p'] = [r['p'][0] + int(rng.integers(-25, 26)), r['p'][1] + int(rng.integers(-25, 26))]; r['ang'] = round(r['ang'] + float(rng.uniform(-0.15, 0.15)), 3)
    if rng.random() < 0.4: mg['p'] = [mg['p'][0] + int(rng.integers(-20, 21)), mg['p'][1] + int(rng.integers(-20, 21))]
    bd = np.array([np.cos(np.radians(t['aim'])), np.sin(np.radians(t['aim']))]); tp = np.asarray(t['p'], float)
    if not seg_clear(tp, tp + bd*t['reach'], lay['planets']) or not (40 < tp[0] < 1110 and 40 < tp[1] < 608): return None
    if not idle_fails(lay): return None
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


if __name__ == '__main__':
    main()
