# T142e Stage 115 피날레 2단계: ① 혜성 흐름(3초 간격, 꼬리 = 움직이는 벽)이 진입 원 바로 앞 길을 가로질러 도착 박자를 모음(mod 180 clu)
#  ② 살아남은 진입 상태로 초대질량 F 위치·고리 위상·Goal 탐색(t142e_fin의 고리 끈 궤적 + 교차 각 계산) ③ 실제 sim36으로 Goal 비율·원본 블랙홀 비율.
# python t142e_fin2.py <seed> <idx> <secs> [rs] → t142e_fin2_<seed>_<idx>.json
import sys, os, json, time, math, numpy as np, sim36
import t142e_g as g, t142e_fin as f
SP = 3.0  # 혜성 간격(초) = 거성 박자 = 고리 틈 반복
def stream(C, u, v, ph0, wb=(0, 0, 1800, 756), m=24 + 140 + 6):
    ts = []
    for k in range(2):
        for b in ((wb[0] - m, wb[0] + wb[2] + m), (wb[1] - m, wb[1] + wb[3] + m)):
            if abs(u[k]) > 1e-9: ts += [(b[0] - C[k])/u[k], (b[1] - C[k])/u[k]]
    ts = np.array(ts)
    # 확장 사각형 안에 있는 선분 구간: 입·출 t
    tin = max(min((wb[0] - m - C[0])/u[0], (wb[0] + wb[2] + m - C[0])/u[0]) if abs(u[0]) > 1e-9 else -1e9,
              min((wb[1] - m - C[1])/u[1], (wb[1] + wb[3] + m - C[1])/u[1]) if abs(u[1]) > 1e-9 else -1e9)
    tout = min(max((wb[0] - m - C[0])/u[0], (wb[0] + wb[2] + m - C[0])/u[0]) if abs(u[0]) > 1e-9 else 1e9,
               max((wb[1] - m - C[1])/u[1], (wb[1] + wb[3] + m - C[1])/u[1]) if abs(u[1]) > 1e-9 else 1e9)
    Lc = tout - tin; n = int(math.ceil(Lc/(SP*v))); per = SP*n; st = C + u*tin
    return [dict(p=(round(float(st[0]), 2), round(float(st[1]), 2)), v=(round(float(u[0]*v), 3), round(float(u[1]*v), 3)), period=per,
                 phase=round(ph0 + SP*i, 3)) for i in range(n)]
def gate(l, E, r, TR0, kG):
    k = int(r.integers(max(5, kG - 100), max(6, kG - 12))); T = TR0
    d = T[min(k + 1, len(T) - 1)] - T[k - 1]; d = d/np.hypot(*d); th = math.radians(r.uniform(60, 120))*(1 if r.random() < .5 else -1)
    u = np.array([d[0]*math.cos(th) - d[1]*math.sin(th), d[0]*math.sin(th) + d[1]*math.cos(th)]); v = r.uniform(float(os.environ.get('VMIN', 45)), float(os.environ.get('VMAX', 75)))
    return stream(T[k], u, v, round(float(r.uniform(0, SP)), 3))
def withc(l, cm): return dict(l, comet=cm)
if __name__ == '__main__':
    seed, idx, secs = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); rs = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    sc, l = json.load(open(f't142e_g_{seed}.json'))[idx]
    E = f.entries(l, n=int(os.environ.get('NE', 240)), rs=rs); r = np.random.default_rng(rs + 11); t0 = time.time()
    res0, TR = f.runnd(f.full(l, None), E); G = np.array(l['G'])
    e0 = 0; T0 = TR[e0]; kG = int(np.where(np.hypot(*(T0 - G).T) < 44)[0][0])
    gates = []; FL = {}
    tg = float(os.environ.get('TG', secs*0.4))
    while time.time() - t0 < tg:
        cm = gate(l, E, r, T0, kG)
        res, fr, ff, _ = f.runall(f.full(withc(l, cm), None), E, maxf=int(os.environ.get('MF', 900)))
        sv = ff >= 0; frac = sv.mean()
        if frac < float(os.environ.get('FMIN', 0.2)) or frac > 0.95: FL['frac'] = FL.get('frac', 0) + 1; continue
        c40 = g.clu(ff[sv], w=int(os.environ.get('CW', 40))); gates.append((c40, frac, cm))
    gates.sort(key=lambda o: -(o[0] + float(os.environ.get('FK', 0))*o[1])); print('gates', len(gates), [(round(a, 3), round(b, 3)) for a, b, _ in gates[:6]], FL, flush=True)
    best = []; smp = [np.array(h['p']) for h in l['smbh']]
    for c40, frac, cm in gates[:3]:
        lc = withc(l, cm); res, fr, ff, _ = f.runall(f.full(lc, None), E, maxf=900); S = [E[i] for i in range(len(E)) if ff[i] >= 0]
        tend = time.time() + (secs - tg)/3
        while time.time() < tend:
            P = np.array([r.uniform(1250, 1650), r.uniform(150, 606)])
            if np.hypot(*(P - G)) < 200 or any(np.hypot(*(P - s)) < 600 for s in smp): continue
            F = dict(p=(round(float(P[0]), 1), round(float(P[1]), 1)), phase=0.0)
            _, TRs = f.runnd(f.full(lc, F), S)
            b = f.best_for(TRs, P, r, S)
            if b is None or b[0] < float(os.environ.get('PRE', 0.75)): continue
            F['phase'] = float(b[2]); Gp = b[1]
            r2, _, _, _ = f.runall(f.full(lc, F, Gp), S); gl = float((r2 == 1).mean())
            rP, _, _, _ = f.runall(f.full(lc, dict(F, item='ability_off'), Gp), S); pl = float((rP == 1).mean())
            out = dict(c40=round(c40, 3), frac=round(float(frac), 3), comet=cm, F=F, G=[round(float(Gp[0]), 1), round(float(Gp[1]), 1)], pre=round(float(b[0]), 3), goal=round(gl, 3), plain=round(pl, 3))
            print({k: out[k] for k in ('c40', 'frac', 'F', 'G', 'pre', 'goal', 'plain')}, flush=True)
            best.append(out); best.sort(key=lambda o: -(o['goal'] - o['plain'])); json.dump(best[:20], open(f't142e_fin2_{seed}_{idx}.json', 'w'))
    print('sec', round(time.time() - t0))
