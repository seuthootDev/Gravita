# T96o 탈출 굽이 탐색: 레일 끝 E(동쪽, 속도 v)에서 행성 P(등급 cls) 곁을 휘어 지나는 궤적 무리.
#  입력 없는 속도 193..313 이 모두 한 점(다음 길 입구) 30 안을 지나고, 빠른 속도(v_e 이상)는 50 밖으로 지나가는 입구 점을 찾는다.
#  사용: python t96o_bend.py Ex Ey cls  (행성 자리 격자)
import sys, numpy as np, sim26 as S
def fam(E, P, cls, vs, maxf=420, W=2400, H=756):
    out = []
    for v in vs:
        l = dict(ship=E, v0=(v, 0.0), fuel=0.0, wb=(0, 0, W, H), planets=[dict(p=P, cls=cls)])
        o = S.run(l, [0], [0], maxf=maxf, trace=True); t = np.array([np.stack(q) for q in o['tr']])[:, :2, 0]
        out.append((int(o['res'][0]), t))
    return out
NI = np.arange(193, 314, 10); BO = np.arange(330, 601, 15)
def best_gate(E, P, cls):
    a = fam(E, P, cls, NI); b = fam(E, P, cls, BO)
    if any(r in (2,) for r, _ in a): return None
    mid = a[len(a)//2][1]; best = None
    for f in range(20, len(mid), 3):
        g = mid[f]
        if not (0 < g[0] < 2400 and 0 < g[1] < 756): break
        dn = max(np.hypot(t[:, 0]-g[0], t[:, 1]-g[1]).min() for _, t in a)
        if dn > 33: continue
        db = [np.hypot(t[:, 0]-g[0], t[:, 1]-g[1]).min() for _, t in b]
        ve = next((v for v, d in zip(BO, db) if d > 42 and all(dd > 42 for dd in db[list(BO).index(v):])), 999)
        if best is None or ve < best[0]: best = (int(ve), (int(g[0]), int(g[1])), round(dn, 1))
    return best
if __name__ == '__main__':
    E = (float(sys.argv[1]), float(sys.argv[2])); cls = int(sys.argv[3]); res = []
    for dx in range(40, 261, 30):
        for dy in range(-160, 161, 20):
            if abs(dy) < 70: continue
            P = (E[0]+dx, E[1]+dy); r = best_gate(E, P, cls)
            if r: res.append((r[0], P, r[1], r[2]))
    res.sort()
    for r in res[:12]: print(r)
