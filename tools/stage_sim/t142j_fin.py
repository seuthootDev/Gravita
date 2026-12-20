# T142j Stage 120 피날레 탐색(독립): 은하수 길 출구 = 고정 자리·방향·속력(상한) → 캐링턴 셋(세로로, 같은 박자) S자 + 반복 FRB 파면 → Goal.
# 도착 때 τ = L 0..359(캐링턴 2h·FRB 180이 360을 나눔). 점수 = 입력 없이 Goal 비율(≥ 0.9), 캐링턴 끔·FRB 한 겹이면 줄어야.
# python t142j_fin.py <seed> <secs> → t142j_fin_<seed>.json
import sys, os, json, time, math, copy, numpy as np
import sim37
U = lambda r, a, b: float(r.uniform(a, b)); rd = lambda p: (round(float(p[0]), 1), round(float(p[1]), 1))
X0, Y0 = float(os.environ.get('FX0', 1900)), float(os.environ.get('FY0', 690))   # 길 출구(위로)
GR = 26 + sim37.REACH
def base(r):
    s = U(r, 130, 200); flip = float(r.choice([3.0, 4.0, 6.0]))
    l = dict(ship=(X0, Y0), v0=(0.0, -s), wb=(0, 0, 2160, 756), fuel=0.5, margin=160.0, vmax=round(s if os.environ.get("VEQ") == "1" else s + U(r, 0, 90), 1),
             planets=[], geo=[], storm=[], smbh=[], turret=[], clouds=[])
    # 반복 FRB(행성 S/M): 출구 아래 옆, 파면이 등을 밂
    cls = int(r.integers(0, 2)); ang = math.radians(U(r, 40, 140)); d = U(r, float(os.environ.get('FD0', 75)), float(os.environ.get('FD1', 170))) + 10*cls
    l['planets'].append(dict(p=rd((X0 + math.cos(ang)*d, Y0 + math.sin(ang)*d)), cls=cls, ab='frb', strong=True, phase=round(U(r, 0, 3), 2)))
    h = int(round(flip*60/2/sim37.CARRINGTON_DIV)); ph = round(U(r, 0, flip), 2)
    y = Y0 - U(r, float(os.environ.get('Z0A', 70)), float(os.environ.get('Z0B', 120))); sd = 1 if r.random() < 0.5 else -1
    for i in range(3):
        rc = U(r, 40, 70) * (1.25 if i == 1 else 1.0)
        l['geo'].append(dict(p=rd((X0 + U(r, -15, 15), y)), r=round(rc, 1), flip=flip, phase=ph, strong=True))
        y -= U(r, float(os.environ.get('ZSA', 100)), float(os.environ.get('ZSB', 150))); sd = -sd
    return l
def runs(l, **kw):
    L = np.arange(0, int(os.environ.get('WW', 90)))
    out = []
    for Lq in L:
        out.append(Lq)
    # 한 번에: L마다 따로 run(L 스칼라) — 360번
    res = []; trs = []
    for Lq in L:
        q = sim37.run(l, [10**6], [10**6], L=int(Lq), maxf=int(Lq) + 900, trace=True, **kw)
        res.append(int(q['res'][0])); trs.append(np.array([(t_[0][0], t_[1][0]) for t_ in q['tr']]))
    return np.array(res), trs
def pick_goal(l, trs, res):
    # 후보 = τ 0 궤적 위 점(위쪽 반, 맵 안), 가장 많은 τ 궤적이 GR 안으로 지나는 점
    best = (0, None)
    t0 = trs[0]
    for k in range(60, len(t0), 6):
        p = t0[k]
        if not (60 < p[0] < 2100 and 50 < p[1] < Y0 - 300): continue
        c = sum(1 for t in trs if len(t) > 0 and (np.hypot(*(t - p).T) < GR - 2).any())
        if c > best[0]: best = (c, p)
    return best
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; n = 0
    while time.time() - t0 < secs:
        l = base(r); n += 1
        res, trs = runs(l)
        c, G = pick_goal(l, trs, res)
        if G is None or c < 0.8*int(os.environ.get('WW', 90)): continue
        # 장애물: 캐링턴 없는 곧은 길 위, 모든 τ 궤적(캐링턴 켬)에서 가장 먼 점 → 정지 소행성(곧장 가면 부딪힘 = 캐링턴 관여)
        lg = copy.deepcopy(l); lg['geo'] = []; _, tg = runs(lg); st_ = tg[0]; bo = (0, None)
        for k in range(20, len(st_), 3):
            p = st_[k]
            if p[1] > Y0 - 60 or p[1] < 80: continue
            dm = min(float(np.hypot(*(t - p).T).min()) for t in trs if len(t))
            if dm > bo[0]: bo = (dm, p)
        if bo[1] is not None and bo[0] >= float(os.environ.get('AMIN', 24)) and os.environ.get('AST', '1') == '1': l['ast'] = [dict(p=rd(bo[1]), v=(0.0, 0.0), phase=0.0)]
        res, trs = runs(l); c, G = pick_goal(l, trs, res)
        if G is None or c < 0.8*int(os.environ.get('WW', 90)): continue
        l['G'] = rd(G); res, _ = runs(l); fr = float((res == 1).mean())
        if fr < 0.8: continue
        lg = copy.deepcopy(l); lg['geo'] = []; fg = float((runs(lg)[0] == 1).mean())
        lf = copy.deepcopy(l); lf['planets'][0]['strong'] = False; ff = float((runs(lf)[0] == 1).mean())
        lo = copy.deepcopy(l); lo['planets'][0]['strong'] = False; lo['planets'][0]['item'] = 'ability_off'; fo = float((runs(lo)[0] == 1).mean())
        s = dict(fr=round(fr, 3), geo_off=round(fg, 3), frb1=round(ff, 3), frb_off=round(fo, 3), score=round(fr - 0.5*fg - 0.5*fo - 0.2*ff, 3))
        print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:10], open(f't142j_fin_{seed}.json', 'w'), default=float)
    print('tried', n, 'sec', round(time.time() - t0))
