# T142j 피날레 2안(대칭): 캐링턴 셋(같은 위상, 축 위 세로)을 반주기 안에 지나 → τ에 따라 모두 왼쪽 또는 모두 오른쪽으로 꺾임(거울 둘)
#  → 축 양쪽 같은 행성 둘이 각자 되돌려 축 위 Goal로 모음. 축 위 정지 소행성 = 캐링턴 끔(곧장) 실패. 반복 FRB = 출구 아래 축 위(등을 밂).
#  τ 0..359 전부에서 입력 없이 Goal 비율(≥ 0.9). python t142j_fin2.py <seed> <secs> → t142j_fin2_<seed>.json
import sys, os, json, time, math, copy, numpy as np, sim37
U = lambda r, a, b: float(r.uniform(a, b)); rd = lambda p: (round(float(p[0]), 1), round(float(p[1]), 1))
X0, Y0 = float(os.environ.get('FX0', 1750)), float(os.environ.get('FY0', 700))
GR = 26 + sim37.REACH
def base(r):
    s = U(r, 120, 200); flip = float(r.choice([float(x) for x in os.environ.get('FLIPS', '6,12').split(',')])); ph = round(U(r, 0, flip), 2)
    l = dict(ship=(X0, Y0), v0=(0.0, -s), wb=(0, 0, 2160, 756), fuel=0.5, margin=160.0, vmax=round(s, 1),
             planets=[dict(p=rd((X0, Y0 + U(r, float(os.environ.get('FB0', 165)), float(os.environ.get('FB1', 195))))), cls=0, ab='frb', strong=True, phase=round(U(r, 0, 3), 2))], geo=[], storm=[], smbh=[], turret=[], clouds=[])
    y = Y0 - U(r, 40, 80); rz = U(r, 30, 50); gap = U(r, 0, 25)
    for i in range(3):
        l['geo'].append(dict(p=rd((X0, y)), r=round(rz, 1), flip=flip, phase=ph, strong=True)); y -= 2*rz + gap
    cls = int(r.integers(0, 3)); dx = U(r, 150, 330); yp = y - U(r, -150, 100)
    for sg in (-1, 1): l['planets'].append(dict(p=rd((X0 + sg*dx, yp)), cls=cls))
    return l
def LC(l):
    h = int(round(l['geo'][0]['flip']*60/sim37.CARRINGTON_DIV)) if l['geo'] else 90
    return int(np.lcm(2*h, 180))
def runs(l, Ls=None):
    Ls = range(0, LC(l), int(os.environ.get('TS', 3))) if Ls is None else Ls
    res = []; trs = []
    for Lq in Ls:
        q = sim37.run(l, [10**6], [10**6], L=int(Lq), maxf=int(Lq) + 1000, trace=True)
        res.append(int(q['res'][0])); trs.append(np.array([(t_[0][0], t_[1][0]) for t_ in q['tr']]))
    return np.array(res), trs
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; n = 0
    while time.time() - t0 < secs:
        l = base(r); n += 1
        if not all(40 < p['p'][1] < 716 and 40 < p['p'][0] < 2120 for p in l['planets']): continue
        res, trs = runs(l)
        # Goal = 축 근처(|x−X0| < 30) 점 중 가장 많은 τ 궤적이 지나는 점(축 아래쪽 출발 길 제외)
        P = np.concatenate([t[len(t)//4:] for t in trs if len(t) > 8]) if trs else np.zeros((0, 2))
        cand = P[(np.abs(P[:, 0] - X0) < 30) & (P[:, 1] < Y0 - 250) & (P[:, 1] > 50)]
        if not len(cand): continue
        cand = cand[np.random.default_rng(0).choice(len(cand), min(60, len(cand)), replace=False)]
        cnt = [sum(1 for t in trs if len(t) and (np.hypot(*(t - c).T) < GR - 2).any()) for c in cand]
        c = cand[int(np.argmax(cnt))]
        if max(cnt) < 0.75*len(trs): continue
        l['G'] = rd(c)
        lg = copy.deepcopy(l); lg['geo'] = []; _, tg = runs(lg, [0]); st_ = tg[0]
        ks = [k for k in range(10, len(st_)) if st_[k][1] < Y0 - 120 and np.hypot(*(st_[k] - c)) > 60]
        if ks:
            bo = max(((min(float(np.hypot(*(t - st_[k]).T).min()) for t in trs if len(t)), k) for k in ks[::3]))
            if bo[0] > 22: l['ast'] = [dict(p=rd(st_[bo[1]]), v=(0.0, 0.0), phase=0.0)]
        fr = float((runs(l)[0] == 1).mean())
        if fr < 0.8: continue
        lg = copy.deepcopy(l); lg['geo'] = []; fg = float((runs(lg)[0] == 1).mean())
        s = dict(fr=round(fr, 3), geo_off=round(fg, 3), ast='ast' in l, score=round(fr - fg, 3)); print(s, flush=True)
        best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:10], open(f't142j_fin2_{seed}.json', 'w'), default=float)
    print('tried', n, 'sec', round(time.time() - t0))
