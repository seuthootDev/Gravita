# T132g 배치 3: 바람 띠 → 짧은 은하수 길(출구 = 블랙홀 중력권) → 마주 쏘는 봉인탄(길 위·출구) → 구름 속 블랙홀 스침 → 웜홀 입구(과녁) → 출구 → Goal
# python t132g_s3.py <seed> <secs>  → t132g_s3_<seed>.json
import sys, json, time, numpy as np, sim33, t132g_s as S
from t132g_s import U, dv, inside, W_, H_
def gen(r):
    y0 = U(r, 200, 330); v = U(r, 90, 140)
    l = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, W_, H_), fuel=round(U(r, 0.8, 1.4), 2), margin=160.0)
    C = np.array([U(r, 260, 420), y0 + U(r, -15, 15)]); ang = U(r, -80, -40)
    aim = -90 + U(r, -25, 25); reach = U(r, 120, 170); tp = C - dv(aim)*reach
    dep = dict(kind='deploy', p=(float(tp[0]), float(tp[1])), aim=round(aim, 2), reach=round(reach, 1), period=480, phase=round(U(r, 0, 8), 3),
               dep=dict(kind='wind', size=(round(U(r, 130, 220)), round(U(r, 100, 160))), ang=round(ang, 2), acc=120.0))
    l0 = dict(l, turret=[dep]); base = sim33.run(dict(l, turret=[]), [0], [0], L=0, maxf=500, trace=True)['tr']
    bx = np.array([[t[0][0], t[1][0]] for t in base]); best = None
    for L in range(0, 480, 24):
        tr = sim33.run(l0, [L], [L], L=L, maxf=L + 500, trace=True)['tr']
        xy = np.array([[t[0][0], t[1][0]] for t in tr]); m = min(len(xy), len(bx))
        d = np.hypot(*(xy[:m] - bx[:m]).T)
        if d.max() > 70 and (best is None or d.max() > best[0]): best = (d.max(), xy, d)
    if best is None: return None
    _, xy, d = best; ks = [k for k in range(len(d)) if d[k] > 70 and inside(xy[k], 50) and xy[k][0] < 700 and xy[k][1] < y0 - 40]
    if not ks: return None
    G0 = xy[ks[r.integers(min(len(ks), 60))]]
    BHp = G0 + np.array([U(r, 280, 520), U(r, 160, 360)])
    if not inside(BHp, 90) or BHp[1] > 640: return None
    E = BHp + dv(U(r, -170, -40))*U(r, 210, 300)
    if not inside(E, 40) or np.hypot(*(E - G0)) < 90: return None
    side = r.choice([-1, 1]); th = np.degrees(np.arctan2(*(BHp - E)[::-1])) + side*U(r, 20, 60); de = dv(th)
    Mid = E - de*U(r, 70, 130) + np.array([-de[1], de[0]])*U(r, -30, 30)
    if not inside(Mid, 30): return None
    tq = E + de*U(r, 380, 560)
    if not inside(tq, 25) or np.hypot(*(tq - BHp)) < 110: return None
    seal = dict(kind='shell', p=(float(tq[0]), float(tq[1])), aim=round(th + 180.0, 2), reach=round(float(np.hypot(*(tq - E))) + U(r, 20, 140), 1), period=240, phase=round(U(r, 0, 4), 3))
    l['turret'] = [dep, seal]
    l['rail'] = [dict(pts=[tuple(map(float, G0)), tuple(map(float, Mid)), tuple(map(float, E))])]
    l['bh'] = [tuple(map(float, BHp))]; l['clouds'] = [dict(p=tuple(map(float, BHp)), r=round(U(r, 140, 200)))]
    l['worm'] = []
    return l
def place(r, l):
    boards = []
    for L in range(0, 480, 16):
        q = sim33.run(l, [L], [L], L=L, maxf=L + 1000)
        if q['board_f'][0] >= 0 and q['exit_f'][0] >= 0: boards.append((L, int(q['exit_f'][0])))
    if len(boards) < 3: return None
    L, ef = boards[r.integers(len(boards))]; A = ef + int(r.integers(-30, 40)); N = int(r.integers(12, int(l['fuel']*60) - 6))
    q, xy = S.tr_xy(l, L, A, N)
    if not len(xy): return None
    oth = [S.tr_xy(l, L, a2, n2)[1] for (a2, n2) in ((A, 0), (A, max(0, N - 10)), (A, N + 10), (A - 20, N), (A + 20, N))]
    BHp = np.array(l['bh'][0]); dB = np.hypot(*(xy - BHp).T); kc = int(np.argmin(dB))
    ks = [k for k in range(kc + 10, len(xy) - 2) if inside(xy[k], 70) and np.hypot(*(xy[k] - BHp)) > 120
          and all(len(ix) and np.hypot(*(ix - xy[k]).T).min() > 32 for ix in oth)]
    if not ks: return None
    k = ks[r.integers(min(len(ks), 150))]; W1 = xy[k]; vd = xy[k + 1] - xy[k]; vd /= np.hypot(*vd)
    for _ in range(30):
        W2 = np.array([U(r, 150, 1450), U(r, 90, 666)]); G = W2 + vd*U(r, 110, 190)
        if inside(G, 60) and np.hypot(*(W2 - BHp)) > 380 and np.hypot(*(G - BHp)) > 380 and np.hypot(*(W2 - W1)) > 250 \
           and np.hypot(*(W2 - np.array(l['rail'][0]['pts'][0]))) > 150 and np.hypot(*(G - np.array(l['turret'][1]['p']))) > 80: break
    else: return None
    l = dict(l); l['worm'] = [dict(p=tuple(map(float, W1)), partner=1, off=(0.0, 0.0)), dict(p=tuple(map(float, W2)), partner=0, off=(0.0, 0.0))]
    l['G'] = (float(G[0]), float(G[1])); return l
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; allv = []; i = 0; st = dict(gen=0, goal=0)
    while time.time() - t0 < secs:
        i += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; l = place(r, l)
        if not l: continue
        st['goal'] += 1; s = S.evals(l, st=(4, 3, 2))
        if not s: continue
        allv.append(s)
        if s.get('score', 0) > 0:
            print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't132g_s3_{seed}.json', 'w'), default=float)
    print('idle>0', sum(1 for v in allv if v['idle']), 'unb>.5', sum(1 for v in allv if v['unb'] > .5), 'Lw>.6', sum(1 for v in allv if v['Lw'] > .6), 'scored', sum(1 for v in allv if 'score' in v))
    print('tries', i, st, 'ev', len(allv), 'kept', len(best), 'sec', round(time.time() - t0))
