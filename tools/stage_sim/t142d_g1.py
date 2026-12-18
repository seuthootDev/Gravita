# T142d Stage 114 본 맵 1 생성기(sim36): 출발 → 혜성 흐름(꼬리 벽) 사이 → 액체질소 서리 → 주황 블랙홀. 박자 240f.
# python t142d_g1.py <seed> <secs> → 후보 json 줄(창·방치 코어·코어 frame)
import sys, json, time, math, numpy as np, sim36
W_, H_ = 1440, 756; PER = 240
def U(r, a, b): return float(r.uniform(a, b))
def comets(c):  # 같은 길·같은 속도, 240f(4초) 간격 위상 차
    n = c['cn']; per = 4.0*n
    return [dict(p=tuple(c['cp']), v=tuple(c['cv']), period=per, phase=c['cph'] + 4.0*i) for i in range(n)]
def lay1(c, oh=True, comet=True, ln2_off=False, fuel=1.0, extra=()):
    P = [dict(p=tuple(c['ln2']), cls=c['ln2c'], ab='ice', strong=True, item='ability_off' if ln2_off else None)] + list(extra)
    l = dict(ship=tuple(c['S']), v0=tuple(c['v0']), wb=(0, 0, W_, H_), fuel=fuel, vmax=600.0, planets=P, moons=[])
    if comet: l['comet'] = comets(c)
    if oh: l['tess'] = dict(hole=[tuple(c['oh'])], room=None, points=[])
    return l
AS = np.arange(0, 61, 4); NS = np.arange(0, 37, 3); AA, NN = [g.ravel() for g in np.meshgrid(AS, NS, indexing='ij')]
def window(l, step=2, maxf=900):
    Ls = np.arange(0, PER, step); R = np.zeros((len(Ls), len(AA)), np.int8); C = np.zeros((len(Ls), len(AA)), int)
    for i, L in enumerate(Ls):
        o = sim36.run(l, L+AA, L+AA+NN, L=int(L), maxf=int(L)+maxf); R[i] = o['res']; C[i] = o['core_f']
    return R, C
def ev(c, step=4):
    R, C = window(lay1(c), step); W = R == 17
    idle = int(W[:, NN == 0].any(1).sum()) if (NN == 0).any() else 0
    idle = int(W[:, (NN == 0)].any(1).sum())
    return dict(win=round(float(W.any(1).mean()), 3), idle=idle, cells=int(W.sum()), cf=[int(C[W].min()), int(C[W].max())] if W.any() else None)
def gen(r):
    S = (U(r, 80, 140), U(r, 480, 640)); a = math.radians(U(r, -15, 5)); sp = U(r, 170, 230)
    cx = U(r, 240, 380); cang = math.radians(U(r, 70, 110)); cs = U(r, 45, 75)   # 흐름: 위에서 아래로(꼬리 위)
    n = int(math.ceil(1150/(4.0*cs))); per = 4.0*n; L_ = cs*per
    cp = (cx - math.cos(cang)*(S[1] + 60), -60.0)   # 출발 높이에서 x≈cx 를 지나게(대략)
    cp = (cx - (S[1] + 60)/math.tan(cang), -60.0)
    c = dict(S=S, v0=(sp*math.cos(a), sp*math.sin(a)), cn=n, cp=cp, cv=(cs*math.cos(cang), cs*math.sin(cang)), cph=U(r, 0, 4),
             ln2=(U(r, 480, 700), S[1] + r.choice([-1, 1])*U(r, 60, 130)), ln2c=int(r.choice([0, 1])),
             oh=(U(r, 720, 980), U(r, 420, 700)))
    if not (40 < c['ln2'][1] < H_ - 40): return None
    return c
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        c = gen(r)
        if c is None: continue
        k += 1; e = ev(c, step=8)
        if e['idle'] == 0 and 0.15 <= e['win'] <= 0.5:
            e2 = ev(c, step=2)
            if e2['idle'] == 0 and 0.15 <= e2['win'] <= 0.42: print(json.dumps(dict(c=c, ev=e2)), flush=True)
    print('tried', k, file=sys.stderr)
