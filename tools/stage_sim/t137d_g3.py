# T137d Stage 104 본 맵 2 생성기 v3(sim34): 본 맵 1(t137d_m1.json)은 그대로 두고, 본 맵 2 요소(반사판 밖 길 · 액체질소 · 제트 j3·j4 · Goal)를
#  본 맵 1 이긴 길(코어까지 궤적 표본)에서 245px 넘게 떨어뜨려 본 맵 1이 비트까지 같게. 제트 둘은 꺾인 길을 가로지름(위상은 나중에 t137d_ph.py).
#  조건: 방치 WIN 0 · 반사판 없음 WIN 0 · WIN ≥ 150 · 꾹 ≤ 15% · 액체질소 → 얼음 비교가 달라짐. python t137d_g3.py <seed> <secs>
import sys, json, time, math, copy, numpy as np, sim34, t137d_g1 as G1, t137d_g2 as G2
C1 = G2.C1; PER = 240; D_MIN = 245.0
def corridor():
    l = G1.lay1(C1); pts = []
    for L in range(0, PER, 6):
        o = sim34.run(l, L+G1.AA, L+G1.AA+G1.NN, L=L, maxf=L+900); k = np.flatnonzero(o['res'] == 17)
        for i in k[::7]:
            q = sim34.run(l, [L+G1.AA[i]], [L+G1.AA[i]+G1.NN[i]], L=L, maxf=int(o['core_f'][i])+1, trace=True)
            pts.append(np.array([[t[0][0], t[1][0]] for t in q['tr']])[::3])
    return np.concatenate(pts)
try: CORR = np.load('_t137d_corr.npy')
except FileNotFoundError: CORR = corridor(); np.save('_t137d_corr.npy', CORR)
def far(p, d=D_MIN): return np.hypot(CORR[:, 0]-p[0], CORR[:, 1]-p[1]).min() >= d
def U(r, a, b): return float(r.uniform(a, b))

def gen(rng):
    S = np.array(C1['S']); v = np.array(C1['v0']); u = v/np.hypot(*v)
    rp = S + u*U(rng, 180, 560); a_in = math.atan2(u[1], u[0]); dev = math.radians(U(rng, 45, 95))*rng.choice([-1, 1]); a_out = a_in + dev
    vo = np.array([math.cos(a_out), math.sin(a_out)])
    c = dict(rf=dict(p=(float(rp[0]), float(rp[1])), ang=float((a_in + a_out)/2), len=float(rng.choice([100.0, 120.0, 140.0]))), ln2c=int(rng.choice([0, 1])))
    def jet_on(q, side):
        n_ = np.array([-vo[1], vo[0]])*side; jp = q + n_*U(rng, 95, 150)
        return dict(p=(float(jp[0]), float(jp[1])), cls=0, ab='giant', dir=float(math.degrees(math.atan2(-n_[1], -n_[0]))), phase=U(rng, 0, 4))
    # 본 맵 1 길에서 먼 쪽(꺾인 쪽 바깥)
    side = 1 if np.cross(u, vo) * 1 > 0 else -1
    s3 = U(rng, 150, 320); s4 = s3 + U(rng, 90, 220)
    c['j3'] = jet_on(rp + vo*s3, side*rng.choice([-1, 1])); c['j4'] = jet_on(rp + vo*s4, side*rng.choice([-1, 1]))
    c['ln2'] = tuple(float(x) for x in rp + vo*U(rng, 150, 520) + np.array([-vo[1], vo[0]])*rng.choice([-1, 1])*U(rng, 110, 200))
    for k in ('j3', 'j4'):
        if not (G1.inside(c[k]['p'], 60) and far(c[k]['p'])): return None
    if not (G1.inside(c['ln2'], 60) and far(c['ln2'])): return None
    B = [c['j3']['p'], c['j4']['p'], c['ln2']]
    for i in range(3):
        for j in range(i+1, 3):
            if math.hypot(B[i][0]-B[j][0], B[i][1]-B[j][1]) < 150: return None
    l = G2.lay2(dict(c, G=(-999, -999)))
    q0 = sim34.run(l, [0], [0], L=0, maxf=1000, trace=True); P0 = np.array([[t[0][0], t[1][0]] for t in q0['tr']])
    if q0['bounces'][0] < 1: return None
    A = int(rng.integers(0, 100)); N = int(rng.integers(9, 46))
    q1 = sim34.run(l, [A], [A+N], L=0, maxf=1000, trace=True); P1 = np.array([[t[0][0], t[1][0]] for t in q1['tr']])
    if q1['bounces'][0] < 1: return None
    bf = int(q1['bounce_f'][0]); idx = [i for i in range(bf + 60, len(P1) - 1) if G1.inside(P1[i], 50) and far(P1[i], 150)]
    if not idx: return None
    g = P1[int(rng.choice(idx))]
    if np.hypot(P0[:, 0]-g[0], P0[:, 1]-g[1]).min() < 75: return None
    for b in B + [C1['lava'], C1['j1']['p'], C1['j2']['p'], C1['tu']['p']]:
        if math.hypot(b[0]-g[0], b[1]-g[1]) < 90: return None
    c['G'] = (float(g[0]), float(g[1])); return c

def score(c):
    l = G2.lay2(c)
    if any(sim34.run(l, [L], [L], L=int(L), maxf=int(L)+1200)['res'][0] == 1 for L in range(0, PER, 6)): return None
    W, _ = G2.grid(l, Ls=G2.LS[::3]); win = W == 1
    if win.sum() < 40: return None
    hold = win.reshape(-1, len(G2.AS), len(G2.NS))[:, :, -1].sum()/win.sum()
    if hold > 0.15: return None
    W0, _ = G2.grid(G2.lay2(c, refl=False), Ls=G2.LS[::2])
    if (W0 == 1).any(): return None
    Wi, _ = G2.grid(G2.lay2(c, ln2_off=True), Ls=G2.LS[::3]); keep = ((Wi == 1) & win).sum()/win.sum(); new = ((Wi == 1) & ~win).sum()/win.sum()
    if keep > 0.85 and new < 0.15: return None
    return dict(W=int(win.sum()), Lw=round(float(win.any(1).mean()), 3), hold=round(float(hold), 3), ln2keep=round(float(keep), 3), ln2new=round(float(new), 3))

if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time(); k = [0, 0, 0]
    while time.time() - t0 < secs:
        c = gen(rng); k[0] += 1
        if c is None: continue
        k[1] += 1; s = score(c)
        if s is None: continue
        k[2] += 1; print('HIT', json.dumps(dict(c=c, s=s)), flush=True)
    print('tried', k)
