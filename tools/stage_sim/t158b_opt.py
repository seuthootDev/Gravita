# T158b Stage 147 점수·다듬기. python t158b_opt.py <seed> <secs> <in.json ...> -> t158b_o_<seed>.json  [o, l, sol3]
#  셋째 바퀴: + 층 3 꼬리 안 해법 띠 bw(≥ 8f 목표, band3). 점수(둘째 바퀴 + 밀기가 자기꼬리 안 비율 tf ≥ 60%, NA=30 권장 — 1600x900에선 꼬리가 출발 130f 넘어서) = 층 1·2 창(L 비율) 15~22% · 층 3 창 15~22% · 층 3 방치·◆ 없이·● 없이 ≤ 2% · 강화 → 원본 30% 이상(캐링턴·FRB = 층 1, 역중력건 = 층 2, 자기꼬리 = 층 3).
import sys, json, time, math, copy, os, numpy as np
from t158b_gen import *
E = math.exp
def band(x, lo=.15, hi=.22, k=20): return E(-k*max(0, lo - x))*E(-k*max(0, x - hi))
def w12(l):
    a = sweep(pl(l), 1)['res'] == 17; b = sweep(pl(l), 2)['res'] == 17; return a, b
def l3(l, **kw):
    A, N = pgrid(l, 0); q = go(pl(l), [np.repeat(LS, len(A)), np.tile(A, len(LS)), np.tile(N, len(LS))], 3, **kw); return (q['res'] == 1).reshape(len(LS), len(A)), A, N
def orig(l, key, i):
    l = copy.deepcopy(l); l[key][i] = dict(l[key][i]); l[key][i].pop('strong', None); return l
def chg(a, b):
    m = max(1, int(a.sum())); return float(((a & ~b).sum() + (b & ~a).sum())/m)
def tailfrac(l, w, A, N):  # 층 3 이긴 칸 중 밀기 프레임 절반 이상이 강화 자기꼬리 안인 비율 (T158b 둘째 바퀴, 판단 ⑤)
    i, j = np.where(w)
    return float(pushin(l, *traces(pl(l), LS[i], A[j], N[j])[1:], A[j], N[j]).mean()) if len(i) else 0.
def band3(l, w, A, N, k=6):  # 셋째 바퀴: 층 3 꼬리 안 해법 띠 — 이긴 칸(꼬리 안) 중 이웃이 많은 k개의 L·A·N ±9 최소 띠, 그 최댓값과 해법
    i, j = np.where(w)
    if not len(i): return 0, None
    kk = pushin(l, *traces(pl(l), LS[i], A[j], N[j])[1:], A[j], N[j]); i, j = i[kk], j[kk]
    if not len(i): return 0, None
    nb = np.array([w[max(0, a - 2):a + 3, :].sum() for a in i]); best = (0, None)
    for t in np.argsort(-nb)[:k]:
        L0, a0, n0 = int(LS[i[t]]), int(A[j[t]]), int(N[j[t]]); P = []
        for d in range(-9, 10): P += [(L0 + d, a0, n0), (L0, max(0, a0 + d), n0), (L0, a0, max(1, n0 + d))]
        P = V_(P).T; P[0] %= PER; h3 = (go(pl(l), list(P), 3)['res'] == 1).reshape(19, 3).T; bw = []
        for h in h3:
            a_ = b_ = 9
            while a_ > 0 and h[a_-1]: a_ -= 1
            while b_ < 18 and h[b_+1]: b_ += 1
            bw.append(int(b_ - a_ + 1) if h[9] else 0)
        if min(bw) > best[0]: best = (min(bw), (L0, a0, n0, bw))
    return best
FINE = int(os.environ.get('FINE', 0))
def FX(l): rr = np.random.default_rng(11); return [rr.integers(0, PER, FINE), rr.integers(0, 175, FINE), rr.integers(3, tk(l, 3) + 1, FINE)]
def score(l, cur=0.):
    a, b = w12(l); o = dict(w1=round(float(a.mean()), 3), w2=round(float(b.mean()), 3)); s = band(o['w1'])*band(o['w2'])
    ov = float((a & b).sum()/max(1, min(a.sum(), b.sum()))); o['ov'] = round(ov, 2); s *= E(-6*max(0, ov - .2))  # 둘째 바퀴: 층 1·2 출발 L이 겹치면 판단 ③이 ①과 같음 -> 겹침 ≤ 20%
    w, A, N = l3(l); n = int(w.sum()); o['n'] = n
    if n < 10: o['s'] = s*n*1e-4; return o
    Lw = float(w.any(1).mean()); o['Lw'] = round(Lw, 3); s *= band(Lw)*min(1, n/150)**.3
    i3 = int((go(pl(l), [LS, 0, 0], 3)['res'] == 1).sum()); nA = int(l3(l, elA=None)[0].sum()); nB = int(l3(l, elB=None)[0].sum()); o.update(i3=i3, nA=nA, nB=nB)
    e3 = int(w[LS < 360].sum()); o['e3'] = e3
    s *= 1/(1 + i3)/(1 + 2*nA)/(1 + 2*nB)*min(1, e3/40)  # 셋째 바퀴: ◆ 없이·● 없이 0을 엄격히(1칸 = 1/3)
    tf = tailfrac(l, w, A, N); o['tf'] = round(tf, 2); s *= .1 + .9*min(1, tf/.6)
    if s < cur: o['s'] = 0; return o
    bw, sol = band3(l, w, A, N); o['bw'] = bw; o['sol'] = sol; s *= min(1, (bw + 1)/9)**2
    if s < cur: o['s'] = 0; return o
    if FINE:  # 셋째 바퀴: 촘촘한 무작위 표본(L·A·N 연속값 FINE개)에서 ◆ 없이·● 없이 이긴 칸 — 거친 격자 사이 낱점 바늘
        nf = int(go(pl(l), FX(l), 3, elA=None)['res'].__eq__(1).sum() + go(pl(l), FX(l), 3, elB=None)['res'].__eq__(1).sum()); o['nf'] = nf; s *= 1/(1 + nf/2)
        if s < cur: o['s'] = 0; return o
    ch = {}
    a2 = sweep(pl(orig(l, 'geo', 0)), 1)['res'] == 17; ch['geo'] = round(chg(a, a2), 2)
    a3 = sweep(pl(orig(l, 'planets', FR)), 1)['res'] == 17; ch['frb'] = round(chg(a, a3), 2)
    b2 = sweep(pl(orig(l, 'turret', 0)), 2)['res'] == 17; ch['gun'] = round(chg(b, b2), 2)
    mi = [i for i, p in enumerate(l['planets']) if p.get('ab') == 'mag'][0]; w2 = l3(orig(l, 'planets', mi))[0]; ch['mt'] = round(chg(w, w2), 2)
    for v in ch.values(): s *= .3 + .7*min(1, v/.3)
    o['ch'] = ch; o['s'] = s; return o
def ok(l):
    P = [p['p'] for p in l['planets']] + [p['p'] for p in l['EA']['planets']]; Wm = [w['p'] for w in l['EB']['worm']]
    return all(inb(p, 60) for p in P) and all(dist(P[i], P[j]) > 130 for i in range(len(P)) for j in range(i)) and inb(l['G'], 50) and inb(l['HA'], 50) and inb(l['HB'], 50) \
        and dist(l['HA'], l['HB']) > 250 and all(inb(w, 60) for w in Wm) and dist(*Wm) > 250 and .3 <= l['fu'][2] <= .95 and 300 <= l['vmax'] <= 560 \
        and all(inb(t['p'], 25) for t in l['turret']) and inb(l['geo'][0]['p'], 60)
def mut(l, r, sc):
    l = copy.deepcopy(l); N_ = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 17))
        if k == 0: l['HA'] = rd(V_(l['HA']) + N_(0, 10*sc, 2))
        elif k == 1: l['HB'] = rd(V_(l['HB']) + N_(0, 10*sc, 2))
        elif k == 2: l['G'] = rd(V_(l['G']) + N_(0, 10*sc, 2))
        elif k == 3: w = l['EB']['worm'][int(r.integers(2))]; w['p'] = rd(V_(w['p']) + N_(0, 8*sc, 2))
        elif k == 4: q = l['EA']['planets'][0]; q['p'] = rd(V_(q['p']) + N_(0, 8*sc, 2))
        elif k == 5: q = l['planets'][int(r.integers(len(l['planets'])))]; q['p'] = rd(V_(q['p']) + N_(0, 6*sc, 2))
        elif k == 6: q = l['planets'][FR]; q['phase'] = round((q['phase'] + N_(0, .1*sc)) % 3, 2)
        elif k == 7: q = l['geo'][0]; q['phase'] = round((q['phase'] + N_(0, .1*sc)) % 8, 2); q['r'] = int(np.clip(q['r'] + N_(0, 4*sc), 50, 120))
        elif k == 8: q = l['turret'][0]; q['phase'] = round((q['phase'] + N_(0, .1*sc)) % 4, 3)
        elif k == 9: l['fu'][2] = round(float(l['fu'][2] + N_(0, .04*sc)), 2); l['vmax'] = float(round(l['vmax'] + N_(0, 10*sc)))
        elif k == 10: l['v0'] = rd(V_(l['v0']) + N_(0, 4*sc, 2))
        elif k == 11:
            mi = [i for i, p in enumerate(l['planets']) if p.get('ab') == 'mag'][0]; q = l['planets'][mi]; q['tail'] = round((q['tail'] + N_(0, 6*sc)) % 360, 1)
        elif k == 13 and l.get('cs'): c = l['cs']; c['ph'] = round((c['ph'] + N_(0, .1*sc)) % 12, 2); c['x'] = round(c['x'] + N_(0, 8*sc), 1)
        elif k == 12: q = l['turret'][0]; q['p'] = rd(V_(q['p']) + N_(0, 8*sc, 2)); tg = l['planets'][PL]['p']; q['aim'] = round(math.degrees(math.atan2(tg[1] - q['p'][1], tg[0] - q['p'][0])), 2); q['reach'] = round(dist(q['p'], tg) - 66, 1)
        elif k == 14: q = l['geo'][0]; q['p'] = rd(V_(q['p']) + N_(0, 6*sc, 2))
        elif k in (15, 16):  # 둘째 바퀴: 행성 L을 크게 옮기고 역중력건을 다시 겨눔(건이 층 2 길에 관여하도록)
            pp = l['planets'][PL]; pp['p'] = rd(V_(pp['p']) + N_(0, 30*sc, 2)); q = l['turret'][0]
            if k == 16: q['p'] = rd(V_(pp['p']) + r.uniform(140, 260)*u(r.uniform(0, 360)))
            q['aim'] = round(math.degrees(math.atan2(pp['p'][1] - q['p'][1], pp['p'][0] - q['p'][0])), 2); q['reach'] = round(dist(q['p'], pp['p']) - 66, 1); q['phase'] = round(float(r.uniform(0, 4)), 3)
    return l
KEYS = ('w1', 'w2', 'ov', 'n', 'Lw', 'e3', 'i3', 'nA', 'nB', 'tf', 'bw', 'nf', 'ch')
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); K = int(os.environ.get('TOP', 6)); it = 0
    pool = sorted([(score(l), l) for f in sys.argv[3:] for o, l, S in json.load(open(f))[:K]], key=lambda x: -x[0]['s'])[:K]
    for o, l in pool: print(round(o['s'], 5), {k: o.get(k) for k in KEYS}, flush=True)
    while time.time() - t0 < secs:
        i = int(r.integers(len(pool))); o, l = pool[i]; l2 = mut(l, r, r.choice([.3, 1, 2])); it += 1
        if not ok(l2): continue
        o2 = score(l2, o['s'])
        if o2['s'] > o['s']: pool[i] = (o2, l2); print(it, i, round(o2['s'], 5), {k: o2.get(k) for k in KEYS}, flush=True)
    pool.sort(key=lambda x: -x[0]['s']); print('it', it, round(time.time() - t0))
    json.dump([[o, l, []] for o, l in pool], open(f't158b_o_{seed}.json', 'w'))
