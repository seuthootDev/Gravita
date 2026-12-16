# T137d Stage 104 본 맵 2 생성기(sim34): 본 맵 1(t137d_m1.json) 위에 오렌지 반사판(답 ◆) · 액체질소 · Goal(제트 둘 사이 쪽)을 무작위로.
#  밀기 하나 [L+A, L+A+N), 박자 240. 조건: 방치 WIN 0 · 요소 없음 WIN 0 · 창 0.15~0.40 · 꾹 적음 · 액체질소 → 얼음 비교가 달라짐 · 본 맵 1 창 유지.
# python t137d_g2.py <seed> <secs>
import sys, json, time, math, copy, numpy as np, sim34, t137d_g1 as G1
W_, H_ = 1440, 756; PER = 240
C1 = json.load(open('t137d_m1.json'))
F2 = 0.8
LS = np.arange(0, PER, 4); AS = np.arange(0, 151, 5); NS = np.arange(0, int(F2*60)+1, 3)
AA, NN = [g.ravel() for g in np.meshgrid(AS, NS, indexing='ij')]
def U(r, a, b): return float(r.uniform(a, b))

def lay2(c, refl=True, ln2_off=False, extra=()):
    c1 = dict(C1, ln2=c['ln2'], ln2c=c['ln2c'], extra=[c[k] for k in ('j3', 'j4') if c.get(k)])
    l = G1.lay1(c1, oh=False, ln2_off=ln2_off); l['fuel'] = F2; l['G'] = tuple(c['G'])
    if refl: l['refl'] = [dict(p=tuple(c['rf']['p']), ang=c['rf']['ang'], len=c['rf']['len'])]
    l['planets'] = l['planets'] + [dict(e) for e in extra]
    return l

def grid(l, Ls=LS):
    W = np.zeros((len(Ls), len(AA)), np.int8); fr = np.zeros((len(Ls), len(AA)), int)
    for i, L in enumerate(Ls):
        o = sim34.run(l, L+AA, L+AA+NN, L=int(L), maxf=int(L)+1200); W[i] = o['res']; fr[i] = o['fr']
    return W, fr

def gen(rng):
    S = np.array(C1['S']); v = np.array(C1['v0']); u = v/np.hypot(*v)
    rp = S + u*U(rng, 180, 520)
    a_in = math.atan2(u[1], u[0]); dev = math.radians(U(rng, 25, 80))*rng.choice([-1, 1])
    # 반사 방향 = a_in + 180 - 2*(a_in - ang) ... 판 각 = 들어온 방향과 나갈 방향의 가운데(법선 기준)
    a_out = a_in + dev; ang = (a_in + a_out)/2 + math.pi/2*0  # 판 방향 = 두 방향 이등분선에 수직인 법선... 아래에서 검사
    ang = (a_in + a_out)/2
    c = dict(rf=dict(p=(float(rp[0]), float(rp[1])), ang=float(ang), len=float(rng.choice([100.0, 120.0, 140.0]))), ln2c=int(rng.choice([0, 1])))
    c['G'] = None
    # 액체질소: 반사된 길 옆(서리 밖으로 꺾음) 또는 곧은 길 옆
    base = rp + np.array([math.cos(a_out), math.sin(a_out)])*U(rng, 120, 400) if rng.random() < 0.5 else S + u*U(rng, 450, 750)
    nrm = np.array([-math.sin(a_out), math.cos(a_out)])*rng.choice([-1, 1])
    c['ln2'] = tuple(float(x) for x in base + nrm*U(rng, 110, 200))
    if not G1.inside(c['ln2'], 60): return None
    vo = np.array([math.cos(a_out), math.sin(a_out)])
    def jet_on(q, dv):
        n_ = np.array([-dv[1], dv[0]])*rng.choice([-1, 1]); jp = q + n_*U(rng, 95, 150)
        return dict(p=(float(jp[0]), float(jp[1])), cls=0, ab='giant', dir=float(math.degrees(math.atan2(-n_[1], -n_[0]))), phase=U(rng, 0, 4))
    c['j3'] = jet_on(rp - u*U(rng, 60, 200), u); c['j4'] = jet_on(rp + vo*U(rng, 60, 200), vo); jp = c['j3']['p']
    if not (G1.inside(c['j3']['p'], 60) and G1.inside(c['j4']['p'], 60)): return None
    if math.hypot(c['j3']['p'][0]-c['j4']['p'][0], c['j3']['p'][1]-c['j4']['p'][1]) < 120: return None
    if math.hypot(c['j4']['p'][0]-c['ln2'][0], c['j4']['p'][1]-c['ln2'][1]) < 170: return None
    if math.hypot(jp[0]-c['ln2'][0], jp[1]-c['ln2'][1]) < 170: return None
    l = lay2(dict(c, G=(-999, -999)))
    def tr(A, N):
        q = sim34.run(l, [A], [A+N], L=0, maxf=1000, trace=True); return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
    q0, P0 = tr(0, 0)
    if q0['bounces'][0] < 1: return None
    A = int(rng.integers(0, 120)); N = int(rng.integers(9, 46)); q1, P1 = tr(A, N)
    if q1['bounces'][0] < 1: return None
    bf = int(q1['bounce_f'][0]); idx = [i for i in range(bf + 40, len(P1) - 1) if G1.inside(P1[i], 50)]
    if not idx: return None
    cross = np.zeros(len(P1), int)
    for jk in ('j1', 'j2'):
        jp = np.array(C1[jk]['p']); d = np.array([math.cos(math.radians(C1[jk]['dir'])), math.sin(math.radians(C1[jk]['dir']))])
        r = P1 - jp; al = r @ d; sd = r[:, 0]*d[1] - r[:, 1]*d[0]
        inb = (al > 50) & (al < 240) & (np.abs(sd) < 20)
        if inb.any(): cross[int(np.argmax(inb)):] += 1
    idx = [i for i in idx if P1[i][0] > 800]
    if not idx: return None
    i = int(rng.choice(idx)); g = P1[i]
    if np.hypot(P0[:, 0]-g[0], P0[:, 1]-g[1]).min() < 75: return None
    c['G'] = (float(g[0]), float(g[1]))
    B = [C1['lava'], C1['j1']['p'], C1['j2']['p'], C1['tu']['p'], C1['oh']]
    if not (G1.inside(c['ln2'], 60) and G1.inside(c['G'], 40)): return None
    for b in B:
        if math.hypot(b[0]-c['ln2'][0], b[1]-c['ln2'][1]) < 170: return None
        if math.hypot(b[0]-c['G'][0], b[1]-c['G'][1]) < 90: return None
    if math.hypot(c['G'][0]-c['ln2'][0], c['G'][1]-c['ln2'][1]) < 110: return None
    return c

REASON = {}
def R(k):
    REASON[k] = REASON.get(k, 0) + 1; return None
def score(c):
    l = lay2(c)
    if any(sim34.run(l, [L], [L], L=int(L), maxf=int(L)+1200)['res'][0] == 1 for L in range(0, PER, 6)): return R(1)
    W, fr = grid(l); win = W == 1
    if win.sum() < 60: return R(2)
    s = dict(W=int(win.sum()), Lw=round(float(win.any(1).mean()), 3))
    hold = win.reshape(len(LS), len(AS), len(NS))[:, :, -1].sum(); s['hold'] = round(float(hold/win.sum()), 3)
    if not (0.12 <= s['Lw'] <= 0.42) or s['hold'] > 0.15:
        print('near', json.dumps(dict(c=c, s=s)), flush=True) if s['Lw'] < 0.6 else None; return R(3)
    W0, _ = grid(lay2(c, refl=False), Ls=LS[::2])
    if (W0 == 1).any(): return R(4)
    Wi, _ = grid(lay2(c, ln2_off=True)); s['ln2keep'] = round(float(((Wi == 1) & win).sum()/win.sum()), 3); s['ln2new'] = int(((Wi == 1) & ~win).sum())
    if s['ln2keep'] > 0.85 and s['ln2new'] < 0.15*win.sum(): return R(5)
    # 본 맵 1 창 다시(액체질소 넣고)
    c1 = dict(C1, ln2=c['ln2'], ln2c=c['ln2c'], extra=[c[k] for k in ('j3', 'j4') if c.get(k)]); w1, _ = G1.window(c1, step=3); s['f1'] = G1.frac(w1)
    if not (0.15 <= s['f1'] <= 0.42): return R(6)
    return s

if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time(); k = [0, 0, 0]
    while time.time() - t0 < secs:
        c = gen(rng); k[0] += 1
        if c is None: continue
        k[1] += 1; s = score(c)
        if s is None: continue
        k[2] += 1; print('HIT', json.dumps(dict(c=c, s=s)), flush=True)
    print('tried', k, sorted(REASON.items()))
