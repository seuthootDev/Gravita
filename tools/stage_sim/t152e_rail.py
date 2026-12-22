# T152e Stage 135 피날레 추천안 (가) "길이 거성을 감는다": 은하수 길이 청색 거성(강화) 둘레를 나선으로 감고(길 위는 중력 없음),
# 길 끝에서 거성의 넓은 영향권(강화 476 > 무효 340) 띠 안으로 나가 거성 중력에 얕게 꺾여 Goal.
# 거성을 빼거나 능력 무효(영향권 340)면 곧게 날아 Goal을 비껴 감. 길 출구 앞뒤 0~7.5px × 플레어 위상 2에서 Goal >= 90%.
# python t152e_rail.py <seed> <secs> [W H vlo,vhi] → t152e_rail_<seed>.json (거성 = (0,0), 길 점·출구·Goal 좌표는 거성 기준)
import sys, json, time, math, numpy as np, sim42 as M
DV = list(np.arange(0., 8., .5)); PH = [0.0, 2.0]; OKMIN = .9
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def spiral(a0, a1, r0, r1, n=None):  # 거성 둘레 a0 → a1 (도, 부호 = 감는 방향), 반지름 r0 → r1
    n = n or max(8, int(abs(a1 - a0)*((r0 + r1)/2)*math.pi/180/14)); t = np.linspace(0, 1, n + 1); a = np.radians(a0 + (a1 - a0)*t); r = r0 + (r1 - r0)*t
    return np.c_[r*np.cos(a), r*np.sin(a)]
def fly(E, d, v, T, G=None, ph=0.0, sun=True, off=False):
    S = [dict(p=(0., 0.), strong=True, phase=ph)] + [] if sun else []
    if off and S: S[0]['item'] = 'ability_off'
    l = dict(ship=tuple(E), v0=(v*d[0], v*d[1]), wb=(-3000, -3000, 6000, 6000), fuel=.1, margin=0., vmax=float(v), planets=[], sun=S)
    if G is not None: l.update(G=G, GR=40.)
    q = M.run(l, [10**6], [10**6], maxf=T, trace=True); return int(q['res'][0]), int(q['fr'][0]), np.array([[z[i][0] for i in range(4)] for z in q['tr']])
def build(r, W, H, VR):
    U = r.uniform; s = int(r.choice([-1, 1])); v = round(U(*VR), 1); a0 = U(0, 360); sweep = U(150, 290); r0 = U(240, 300); r1 = U(345, 440)
    P = spiral(a0, a0 + s*sweep, r0, r1); out = math.radians(U(-25, 10)*s)  # 마지막 선분을 살짝 바깥(-)·안(+)으로
    d = P[-1] - P[-2]; d = d/np.hypot(*d); c, sn = math.cos(out), math.sin(out); d = np.array([d[0]*c - d[1]*sn, d[0]*sn + d[1]*c]); E = P[-1] + d*14
    P = np.vstack([P, E]); res, fr, X = fly(E, d, v, 500)
    if res > 1 and len(X) < 60: return 'crash'
    dist = np.hypot(*X[:, :2].T)
    if dist.min() < 240: return 'close'
    hh = np.degrees(np.unwrap(np.arctan2(X[:, 3], X[:, 2]))); _, _, Xs = fly(E, d, v, 500, sun=False); best = None
    for j in range(25, min(len(X), len(Xs)) - 2, 4):
        Gp = X[j, :2]; bend = (hh[j] - hh[0])*s
        if not (15 < abs(bend) < 80): continue
        if np.hypot(*Gp) < 300: continue
        if np.hypot(*(Gp - Xs[:, :2]).T).min() < 110: continue  # 거성 없이 곧게 가도 Goal 곁
        A = np.vstack([P, X[:j, :2], [[-130, -130], [130, 130]]]); bx = np.ptp(A, axis=0)
        if bx[0] > W or bx[1] > H: continue
        G = rd(Gp); al = [fly(E + d*dv, d, v, j + 60, G=G, ph=ph) for dv in DV for ph in PH]; ok = float(np.mean([x[0] == 1 for x in al]))
        if ok < OKMIN: continue
        if fly(E, d, v, j + 400, G=G, sun=False)[0] == 1 or fly(E, d, v, j + 400, G=G, off=True)[0] == 1: continue
        if any(fly(E, d, v_, j + 90, G=G)[0] != 1 for v_ in (v - 6, v + 6)): rv = 0
        else: rv = 1
        frs = [x[1] for x in al if x[0] == 1]; miss = float(np.hypot(*(Gp - Xs[:, :2]).T).min())
        sc = round(ok*3 + rv + min(miss, 250)/250 + sweep/300 - j/400 - max(bx)/2500, 3)
        o = dict(s=s, v=v, a0=round(a0, 1), sweep=round(sweep, 1), r0=round(r0, 1), r1=round(r1, 1), out=round(math.degrees(out), 1), rail=[rd(p) for p in P], E=rd(E), d=rd(d*1000), G=G, n=j,
                 bend=round(float(bend), 1), miss=round(miss), ok=round(ok, 3), rv=rv, spread=int(max(frs) - min(frs)), box=[A.min(0).round().tolist(), A.max(0).round().tolist()], mind=round(float(dist[:j].min())), score=sc)
        if best is None or sc > best['score']: best = o
    return best or 'goal'
if __name__ == '__main__':
    r = np.random.default_rng(int(sys.argv[1])); W, H = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (900., 700.)
    VR = tuple(map(float, sys.argv[5].split(','))) if len(sys.argv) > 5 else (240., 380.)
    t0 = time.time(); best = []; D = {}; n = 0
    while time.time() - t0 < float(sys.argv[2]):
        n += 1; o = build(r, W, H, VR)
        if isinstance(o, dict): best.append(o); best.sort(key=lambda x: -x['score']); best = best[:20]
        else: D[o] = D.get(o, 0) + 1
    json.dump(best, open(f't152e_rail_{sys.argv[1]}.json', 'w')); print('tried', n, D, 'found', len(best))
    for b in best[:8]: print({k: b[k] for k in ('score', 'ok', 'rv', 'v', 's', 'sweep', 'r0', 'r1', 'out', 'bend', 'miss', 'n', 'spread', 'mind', 'box', 'G', 'E')})
