# T158c Stage 148 둘째 바퀴 생성기 — 순서 바꿈(첫 바퀴 배운 것: 블랙홀 A를 먼저 맞추면 지도가 층 1 실 한 가닥 말고 다 죽음).
#  ① 바탕(st0 -> st_bodies -> st_turrets) + 밀기 다발 살아남음(결과 0·4) >= SV0 거름
#  ② ● 허리케인 공전(행성 M) + 층 2 밀기 판 블랙홀 B (st_hu2, 허리케인 없이 문 B 0·방치 0)
#  ③ 블랙홀 A 마지막(st_holeA) -> tune12(봉인탄·마그네타·빔 흔들기, 점수 = 층 1 창 + 층 2 창 둘 다 HLO~HHI, 층 2 허리케인 없이 0)
#  (층 3 웜홀·TGF·Goal은 셋째 바퀴: 블랙홀은 층 3에 없어서 뒤에 붙여도 층 1·2를 안 바꿈 — 허리케인·포대는 이미 고정)
# python t158c_g2.py <seed> <secs> -> t158c_q_<seed>.json   env: SV0(기본 .3) + t158c_g env 그대로
import sys, json, time, copy, os, numpy as np, t158c_g as g
SV0 = float(os.environ.get('SV0', .3)); FINE = int(os.environ.get('FINE', 1)); FAIL = g.FAIL; L2S = []; DIR = os.path.dirname(os.path.abspath(__file__)); SEED = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 0
def surv(r, l, n=1500):
    t = g.tk(l, 1); X = [r.integers(0, g.PER, n), r.integers(0, 211, n), r.integers(3, t + 1, n)]
    return float(np.isin(g.go(l, X, 1, 700)['res'], (0, 4)).mean())
def ok2(l):  # 층 2: 허리케인 없이 문 B 0 · 방치 0
    return not (g.grid1 if FINE else g.gc)(l, 2, elA=None).any() and not (g.go(l, [g.L2, 0, 0], 2, 1400)['res'] == 17).any()
def score(l):
    try:
        gg = g.grid1 if FINE else g.gc; w1 = g.window(gg(l, 1)); w2 = g.window(gg(l, 2))  # 거친 gc는 창을 0.6~1.8배로 잘못 잼(A·N 칸) -> 기본 고운 격자
    except AssertionError: return None
    if g.idle(l, 1) or not ok2(l): return None
    return g.wd(w1) + g.wd(w2), w1, w2
def tune12(r, l, n=int(os.environ.get('NT', 40))):
    s = score(l)
    if s is None: return None
    best = (s[0], l, s[1], s[2])
    for it in range(n):
        if best[0] == 0: break
        l2 = copy.deepcopy(best[1]); k = int(r.random()*4)
        G = g.gc(l2, 1); idx = np.argwhere(G)
        if k < 2 and len(idx):  # 봉인탄을 층 1 이긴 밀기 시작 자리로
            i = idx[r.integers(len(idx))]; L, A = int(g.LC[i[0]]), int(i[1]*8)
            q, T = g.xy(l2, [L, A, int(3 + i[2]*4)], 1); A = min(A + int(r.integers(-10, 25)), len(T) - 1)
            if A < 1: continue
            c = T[A, :2] + r.uniform(0, 30)*g.u(r.uniform(0, 360)); bp = c + r.uniform(150, 260)*g.u(r.uniform(0, 360))
            if not g.inb(bp, 30) or any(g.dist(bp, q_['p']) < 130 for q_ in l2['planets']) or g.dist(bp, l2['turret'][0]['p']) < 100: continue
            l2['turret'][1] = dict(l2['turret'][1], p=g.rd(bp), aim=round(float(np.degrees(np.arctan2(c[1] - bp[1], c[0] - bp[0]))), 2), reach=round(g.dist(bp, c), 1), phase=round(float(r.uniform(0, 4)), 3))
        elif k == 2:  # 연사 빔 길이·각·위상
            t0 = l2['turret'][0]; l2['turret'][0] = dict(t0, aim=round(t0['aim'] + r.uniform(-6, 6), 2), reach=round(max(60, t0['reach'] + r.uniform(-40, 60)), 1), phase=round(float((t0['phase'] + r.uniform(-.3, .3)) % 4), 3))
        else:  # 블랙홀 A·B를 조금 옮김(층 1·2 창 맞춤)
            key = 'HA' if r.random() < .5 else 'HB'; p = l2[key]; p2 = (p[0] + r.uniform(-40, 40), p[1] + r.uniform(-40, 40))
            if not g.inb(p2, 70) or g.dist(p2, l2['ship']) < 320 or any(g.dist(p2, q_['p']) < g.M.PLANET[q_['cls']][0] + 80 for q_ in l2['planets']): continue
            l2[key] = g.rd(p2)
        s = score(l2)
        if s and s[0] < best[0]: best = (s[0], l2, s[1], s[2])
    return best
LQ = np.arange(0, g.PER, 32)
def qw(l):  # 층 1 창(아주 거친 격자, 블랙홀 A 자리 훑기용)
    t = g.tk(l, 1); As = np.arange(0, 220, 16); Ns = np.arange(3, t + 1, 8)
    LL, AA, NN = [x.ravel() for x in np.meshgrid(LQ, As, Ns, indexing='ij')]
    return float((g.go(l, [LL, AA, NN], 1, 700)['res'] == 17).reshape(len(LQ), -1).any(1).mean())
def okp(l, p): return g.inb(p, 70) and g.dist(p, l['ship']) >= 320 and g.dist(p, l['HB']) >= 250 and all(g.dist(p, q['p']) >= g.M.PLANET[q['cls']][0] + 80 for q in l['planets'])
def ha_scan(l):  # 블랙홀 A: 80px 격자 전부 -> 창 .12~.3 자리 40px 다듬기 -> gc 창·방치 0 중 HLO~HHI에 가장 가까운 곳 (첫 바퀴 st_holeA 밀도 칸은 살아남음 많은 바탕에서 칸 0)
    res = [(qw(dict(l, HA=(x, y))), (x, y)) for x in range(80, g.W - 40, 80) for y in range(80, g.H - 40, 80) if okp(l, (x, y))]
    seeds = [p for w, p in res if .08 <= w <= .4]
    fine = [(qw(dict(l, HA=(p[0] + dx, p[1] + dy))), (p[0] + dx, p[1] + dy)) for p in seeds for dx in (-40, 0, 40) for dy in (-40, 0, 40) if okp(l, (p[0] + dx, p[1] + dy))]
    fine = sorted(set(fine)); fine = [z for z in fine if not g.idle(dict(l, HA=z[1]), 1) or g.no('hai')]  # 방치가 블랙홀 A로 끌려가는 자리를 먼저 거름(첫 시도: 창 맞는 자리 거의 다 방치 끌림)
    fine.sort(key=lambda z: abs(z[0] - .185)); best = None
    for w0, p in fine[:int(os.environ.get("NHF", 12))]:
        l2 = dict(copy.deepcopy(l), HA=(float(p[0]), float(p[1])))
        w = g.window(g.gc(l2)); d = g.wd(w)
        if best is None or d < best[0]: best = (d, l2, w)
        if d == 0: break
    if best is None: return g.no('ha0')
    if best[0] > .06: return g.no('haw')
    return best[1], best[2]
def gen(seed, secs):
    r = np.random.default_rng(seed); t0 = time.time(); out = []; st = dict(base=0, sv=0, l2=0, ha=0)
    while time.time() - t0 < secs:
        l = g.st0(r); l['fu'][1] = l['fu'][0]
        if not g.st_bodies(r, l) or not g.st_turrets(r, l): continue
        st['base'] += 1
        if surv(r, l) < SV0: g.no('sv'); continue
        st['sv'] += 1; l['HA'] = None
        res = g.st_hu2(r, l)
        if not res: continue
        l, w2 = res; st['l2'] += 1; print('L2', round(w2, 3), flush=True)
        L2S.append(dict(copy.deepcopy(l), _w2=round(w2, 3)))
        json.dump(L2S, open(os.path.join(DIR, f't158c_l2q_{SEED}.json'), 'w'), indent=0)
        l.pop('HA', None); ha = ha_scan(l)
        if not ha: continue
        l = ha[0]; st['ha'] += 1
        tb = tune12(r, l)
        if not tb: g.no('t12x'); continue
        d, l, w1, w2 = tb; print('tuned', round(w1, 3), round(w2, 3), flush=True)
        if d > .02: g.no('t12'); continue
        G = g.grid1(l); w1 = g.window(G); G2 = g.grid1(l, 2); w2 = g.window(G2)
        print('fine', round(w1, 3), round(w2, 3), flush=True)
        if not (.15 <= w1 <= .22 and .15 <= w2 <= .22): g.no('fine'); continue  # 기준 그대로(tune은 env HLO·HHI로 안쪽을 노림)
        iv = g.inv1(l, G); info = dict(w1=round(w1, 3), w2=round(w2, 3), inv1=iv, band1=g.bands1(l, G), band2=g.bands1(l, G2), n1=int(G.sum()), n2=int(G2.sum()))
        l['_i'] = info; out.append(l); print('ok', len(out), info, flush=True)
        json.dump(out, open(os.path.join(DIR, f't158c_q_{SEED}.json'), 'w'), indent=0)
    print('stages', st)
    return out
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2])
    out = gen(seed, secs)
    json.dump(L2S, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f't158c_l2q_{seed}.json'), 'w'), indent=0)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f't158c_q_{seed}.json'), 'w'), indent=0)
    print('seed', seed, 'found', len(out), 'FAIL', dict(sorted(FAIL.items(), key=lambda x: -x[1])))
