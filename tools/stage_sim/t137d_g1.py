# T137d Stage 104 본 맵 1 생성기(sim34): 출발 → 액체질소 서리 스침 → 빙결탄 줄 → 용암 M 휨 → 자이언트 제트 빔 줄 → 주황 블랙홀(길 위).
#  박자 240f(제트 고정 240, 포대 period 240). 창 = 방치 출발 L 0..239 중 코어(17) 비율. 목표 0.2~0.4, 포대 없음·제트 없음·용암 → 화염 비교가 달라야 함.
# python t137d_g1.py <seed> <secs> → stdout HIT json
import sys, json, time, math, copy, numpy as np, sim34
W_, H_ = 1440, 756; PER = 240
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=40): return m < p[0] < W_ - m and m < p[1] < H_ - m

def lay1(c, oh=True, tur=True, jet=True, lava_off=False, ln2_off=False):
    P = ([dict(p=tuple(c['ln2']), cls=c['ln2c'], ab='ice', strong=True, item='ability_off' if ln2_off else None)] if c.get('ln2') else []) + [
         dict(p=tuple(c['lava']), cls=1, ab='fire', strong=True, item='ability_off' if lava_off else None)]
    for jk in ('j1', 'j2'):
        if jet and c.get(jk) and jet != jk: P.append(dict(p=tuple(c[jk]['p']), cls=1, ab='giant', dir=c[jk]['dir'], phase=c[jk]['phase']))
    for e in c.get('extra', []): P.append(dict(e))
    l = dict(ship=tuple(c['S']), v0=tuple(c['v0']), wb=(0, 0, W_, H_), fuel=1.0, vmax=600.0, planets=P, moons=[])
    if tur and c.get('tu'): l['turret'] = [dict(kind='freeze', p=tuple(c['tu']['p']), aim=c['tu']['aim'], reach=c['tu']['reach'], period=PER, phase=c['tu']['phase'])]
    if oh: l['tess'] = dict(hole=[tuple(c['oh'])], room=None, points=[])
    return l

def trace(l, L=0, maxf=900):
    q = sim34.run(l, [L], [L], L=L, maxf=L+maxf, trace=True)
    return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])

TF = 36; AS = np.arange(0, 61, 4); NS = np.arange(2, TF+1, 2); AA, NN = [g.ravel() for g in np.meshgrid(AS, NS, indexing='ij')]
def window(c, step=2, idle=False, **kw):
    l = lay1(c, **kw); Ls = np.arange(0, PER, step); out = np.zeros((len(Ls), len(AA)), np.int8); cf = np.zeros((len(Ls), len(AA)), int)
    for i, L in enumerate(Ls):
        a = np.zeros(1, int) if idle else AA; n = np.zeros(1, int) if idle else NN
        o = sim34.run(l, L+a, L+a+n, L=int(L), maxf=int(L)+900); out[i, :len(a)] = o['res']; cf[i, :len(a)] = o['core_f']
    return out, cf
def frac(w): return round(float((w == 17).any(1).mean()), 3)

def perp_pt(rng, P, i, d0, d1):
    a = P[min(i+1, len(P)-1)] - P[max(i-1, 0)]; a = a/ (np.hypot(*a)+1e-9); n = np.array([-a[1], a[0]])*rng.choice([-1, 1])
    d = U(rng, d0, d1); return P[i] + n*d, d

REASON = {}
def R(k):
    REASON[k] = REASON.get(k, 0) + 1; return None

def gen(rng):
    S = (U(rng, 90, 150), U(rng, 300, 460)); ang = math.radians(U(rng, -12, 12)); sp = U(rng, 170, 240)
    c = dict(S=S, v0=(sp*math.cos(ang), sp*math.sin(ang)), ln2c=int(rng.choice([0, 1])))
    def on_line(x, off):
        t = (x - S[0])/math.cos(ang); px = S[0] + t*math.cos(ang); py = S[1] + t*math.sin(ang)
        return (px - math.sin(ang)*off, py + math.cos(ang)*off)
    c['ln2'] = None; ln2x = on_line(U(rng, 380, 560), 0)
    c['lava'] = on_line(U(rng, 680, 960), rng.choice([-1, 1])*U(rng, 100, 210))
    if not inside(c['lava'], 70): return R(1)
    q, P = trace(lay1(c, oh=False, tur=False, jet=False, lava_off=True), maxf=900)
    if len(P) < 150: return R(2)
    qh = sim34.run(lay1(c, oh=False, tur=False, jet=False), [0], [0], L=0, maxf=900)
    if qh['res'][0] != 8: return R(3)
    fh = int(qh['fr'][0]); ins = [i for i in range(fh+5, min(fh+200, len(P)-3)) if inside(P[i], 60)]
    if len(ins) < 5: return R(4)
    ib = int(rng.choice(ins))
    c['oh'] = tuple(float(v) for v in P[ib])
    l0 = lay1(c, tur=False, jet=False); o = sim34.run(l0, [0], [0], L=0, maxf=900)
    if o['res'][0] == 17: return R(5)
    o = sim34.run(l0, AA, AA+NN, L=0, maxf=900); ok = o['res'] == 17
    if ok.sum() < 8: return R(6)
    k = int(np.flatnonzero(ok)[ok.sum()//2]); cf = int(o['core_f'][k])
    q = sim34.run(l0, [AA[k]], [AA[k]+NN[k]], L=0, maxf=cf, trace=True); P2 = np.array([[t[0][0], t[1][0]] for t in q['tr']])
    # 포대: 서리와 용암 사이 길 점
    dn = np.hypot(P2[:, 0]-ln2x[0], P2[:, 1]-ln2x[1]); i0 = int(np.argmin(dn)); i1 = int(np.argmin(np.hypot(P2[:, 0]-c['lava'][0], P2[:, 1]-c['lava'][1])))
    if i1 - i0 < 10: return R(7)
    it = int(rng.integers(i0, i1)); arc = np.r_[0, np.cumsum(np.hypot(*np.diff(P2, axis=0).T))]
    ks = np.flatnonzero((arc > arc[it] + 150) & (arc < arc[it] + 380))
    if len(ks) == 0: return R(8)
    kk = int(rng.choice(ks)); tp, _ = perp_pt(rng, P2, kk, 30, 45)
    if not inside(tp, 25): return R(9)
    d = float(np.hypot(P2[it][0]-tp[0], P2[it][1]-tp[1]))
    aim = math.degrees(math.atan2(P2[it][1]-tp[1], P2[it][0]-tp[0]))
    c['tu'] = dict(p=(float(tp[0]), float(tp[1])), aim=float(aim), reach=float(d + U(rng, 10, 60)), phase=U(rng, 0, 4))
    # 제트: 용암 뒤 ~ 코어 앞 길 점, 빔이 길을 가로지름
    if len(P2) - 10 <= kk + 5: return R(10)
    ij = int(rng.integers(kk + 5, len(P2) - 10)); jp, d = perp_pt(rng, P2, ij, 90, 200)
    if not inside(jp, 60): return R(11)
    c['j1'] = dict(p=(float(jp[0]), float(jp[1])), dir=float(math.degrees(math.atan2(P2[ij][1]-jp[1], P2[ij][0]-jp[0]))), phase=U(rng, 0, 4))
    i2 = int(rng.integers(kk + 5, len(P2) - 10))
    if abs(i2 - ij) < 25: return R(12)
    jp, d = perp_pt(rng, P2, i2, 90, 200)
    if not inside(jp, 60): return R(13)
    c['j2'] = dict(p=(float(jp[0]), float(jp[1])), dir=float(math.degrees(math.atan2(P2[i2][1]-jp[1], P2[i2][0]-jp[0]))), phase=U(rng, 0, 4))
    if math.hypot(c['j1']['p'][0]-c['j2']['p'][0], c['j1']['p'][1]-c['j2']['p'][1]) < 140: return R(14)
    for q_ in (c['tu']['p'], c['j1']['p'], c['j2']['p']):
        if math.hypot(q_[0]-c['oh'][0], q_[1]-c['oh'][1]) < 90: return R(15)
    if math.hypot(c['j1']['p'][0]-c['lava'][0], c['j1']['p'][1]-c['lava'][1]) < 150: return R(16)
    bodies = [c['lava'], c['j1']['p'], c['j2']['p'], c['oh']]
    for i in range(len(bodies)):
        for j in range(i+1, len(bodies)):
            if math.hypot(bodies[i][0]-bodies[j][0], bodies[i][1]-bodies[j][1]) < 170: return R(17)
    for b_ in bodies:
        if math.hypot(b_[0]-c['tu']['p'][0], b_[1]-c['tu']['p'][1]) < 95: return R(18)
    return c

def score(c):
    wi, _ = window(c, step=4, idle=True)
    if (wi[:, 0] == 17).any(): return None
    w, cf = window(c); f = frac(w)
    if not (0.15 <= f <= 0.45): return None
    f_t = frac(window(c, tur=False)[0]); f_j = frac(window(c, jet=False)[0])
    if abs(f_t - f) < 0.08 or abs(f_j - f) < 0.08: return None
    wl, _ = window(c, step=4, idle=True, lava_off=True); w_l = frac(window(c, step=4, lava_off=True)[0]); w_n = frac(window(c, step=4, ln2_off=True)[0])
    return dict(f=f, f_t=f_t, f_j=f_j, idle_fire=round(float((wl[:, 0] == 17).mean()), 3), f_lava=w_l, f_ln2=w_n,
                idle_fail=''.join(sorted(set(str(int(x)) for x in wi[:, 0]))), win=int((w == 17).sum()), core=[int(cf[w == 17].min()), int(cf[w == 17].max())])

if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time(); k = [0, 0, 0]
    while time.time() - t0 < secs:
        c = gen(rng); k[0] += 1
        if c is None: continue
        k[1] += 1; s = score(c)
        if s is None: continue
        k[2] += 1
        print('HIT', json.dumps(dict(c=c, s=s)), flush=True)
    print('tried', k, sorted(REASON.items()))
