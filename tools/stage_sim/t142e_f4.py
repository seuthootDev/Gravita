# T142e Stage 115 피날레 탐색(새 무대): 진입 원 = 퍼즐 G의 은하수 길 입구 → 길 끝 E(방향 th)에서 직선 → 가속 반사판(튕긴 뒤 × 1.2 → 상한 VM으로 잘림 = 속력 하나)
#  → 행성 곁 휨 → Goal. 길 끝 속력 SP(121~225) 전부 WIN, 원본 반사판(무효)이면 전부 못 닿음. python t142e_f4.py <seed> <secs> → t142e_f4_<seed>.json
import sys, json, time, math, numpy as np, sim36
import os
VM = 145.0; SP = [int(x) for x in np.arange(121, 230, int(os.environ.get("SPS", 4)))]
def lay(E, th, R, P, G=None, refoff=False):
    d = dict(ship=tuple(E), v0=(0.0, 0.0), wb=(0, 0, 1800, 756), fuel=0.0, margin=160.0, vmax=VM, planets=[dict(p=tuple(P['p']), cls=P['cls'])],
             sun=[], smbh=[], refl=[dict(R, boost=True, **({'item': 'ability_off'} if refoff else {}))], clouds=[], comet=[])
    if G is not None: d['G'] = tuple(G)
    return d
def run(E, th, R, P, G=None, refoff=False, trace=False):
    out = []
    for s in SP:
        d = lay(E, th, R, P, G, refoff); d['v0'] = (s*math.cos(th), s*math.sin(th)); d['vmax'] = 500.0  # 진입 전 상한 500, 진입 = 출발 자리
        d['fin'] = dict(p=tuple(E), r=5.0, vmax=VM)
        out.append(sim36.run(d, [0], [0], L=0, maxf=900, trace=trace))
    return out
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; FL = {}
    while time.time() - t0 < secs:
        E = np.array([r.uniform(1180, 1400), r.uniform(120, 640)]); th = r.uniform(-math.pi, math.pi)
        dl = r.uniform(80, 220); C = E + dl*np.array([math.cos(th), math.sin(th)])
        if not (1200 < C[0] < 1760 and 50 < C[1] < 706): continue
        ang = th + math.pi/2 + r.uniform(-0.6, 0.6); R = dict(p=(float(C[0]), float(C[1])), ang=round(float(ang), 4), len=round(r.uniform(100, 130), 1))
        q = run(E, th, R, dict(p=(-9999, -9999), cls=0), trace=True)[0]
        if q['bounces'][0] < 1: continue
        T = np.array([[t[0][0], t[1][0]] for t in q['tr']]); kb = int(q['bounce_f'][0])
        if kb + 30 >= len(T): continue
        k = int(r.integers(kb + 20, min(len(T) - 1, kb + 150))); dv = T[k + 1] - T[k - 1]; dv /= np.hypot(*dv)
        sd = 1 if r.random() < .5 else -1; cls = int(r.integers(1, 3)); Pp = T[k] + np.array([-dv[1], dv[0]])*sd*r.uniform(70, 160)
        if not (1180 < Pp[0] < 1740 and 60 < Pp[1] < 696) or np.hypot(*(Pp - np.array([1072, 367]))) < 230: continue
        P = dict(p=(float(Pp[0]), float(Pp[1])), cls=cls)
        q = run(E, th, R, P, trace=True)[2]
        pass
        T = np.array([[t[0][0], t[1][0]] for t in q['tr']])
        ks = [g for g in range(k + 40, len(T), 4) if 1180 < T[g][0] < 1740 and 60 < T[g][1] < 696 and np.hypot(*(T[g] - Pp)) > 90 and np.hypot(*(T[g] - C)) > 120]
        if not ks: continue
        G = T[ks[r.integers(len(ks))]]
        ok = all(x['res'][0] == 1 for x in run(E, th, R, P, G))
        FL['g']=FL.get('g',0)+1
        if not ok: continue
        FL['ok']=FL.get('ok',0)+1
        off = sum(x['res'][0] == 1 for x in run(E, th, R, P, G, refoff=True))
        fr = [int(x['fr'][0]) for x in run(E, th, R, P, G)]
        o = dict(E=[round(float(E[0]), 1), round(float(E[1]), 1)], th=round(float(th), 4), R=R, P=P, G=[round(float(G[0]), 1), round(float(G[1]), 1)], off=int(off), fr=fr)
        FL.setdefault('offs',[]).append(off)
        print(o, flush=True); best.append(o); best.sort(key=lambda z: z['off']); json.dump(best, open(f't142e_f4_{seed}.json', 'w'))
    print(FL); print('n', len(best), 'sec', round(time.time() - t0))
