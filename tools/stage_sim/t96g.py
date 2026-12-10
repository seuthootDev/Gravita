# T96g 피날레 규칙 바꿈(sim24): 피날레 진입 뒤에도 평소 구간(입력·실패·Goal), 진입은 속도 상한만 푼다.
#  사용: python t96g.py eq [seed 수]  — 피날레 없는 배치에서 sim24 == sim23(비트까지)
#        python t96g.py obj            — 테스트 씬(T91_FinaleMag·T96c_FinaleRide) 기대값 = ReplayRunner OBJ 줄
#        python t96g.py s55 | s50 [old] — 퍼즐 표에서 피날레에 들어간 원소의 추진을 진입에서 잘라 → 입력 없이 Goal 비율
#  프레임 규약(t91): 엔진 frames = Goal WIN fr · MAP_OUT/SGR fr − 1 · 몸 충돌 fr + 1. finage(엔진) = 결과 frame − 진입 frame(= fin_f − 1).
import os, sys, json, numpy as np
import sim23, sim24
CODE = {1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 8: 'HEAT', 14: 'SGR'}


def eng_frames(c, f):
    return f if c == 1 else (f - 1 if c in (4, 14) else f + 1)


def eq(seed=0, cnt=60):
    import t106
    rng = np.random.default_rng(seed); fails = tot = 0
    todo = [c for c in t106.cases(rng) if not c[1].get('fin')] + [('kitchen%d' % i, k, 0, {}) for i, k in enumerate(t106.kitchen(rng) for _ in range(cnt)) if not k.get('fin')]
    for nm, lay, L0, kw0 in todo:
        for rep in range(3):
            n = 200 if rep < 2 else 12
            A, B, kw = t106.rnd_args(rng, n, lay)
            if rep == 0: kw['L'] = L0; kw.update(kw0)
            kw['trace'] = rep == 2
            bad = t106.same(sim23.run(lay, A, B, **kw), sim24.run(lay, A, B, **kw)); tot += n
            if bad: fails += 1; print('DIFF', nm, rep, bad, flush=True)
    print('cases', len(todo), 'runs', tot, 'fails', fails)


# 테스트 씬 배치(t91.FIN·t96c_fin.BASE와 같음). 피날레 길 기믹은 처음부터 planets(평소 기믹).
FB = dict(p=(640, 422), cls=0, ab='magnetar', spin=1)
MAG = dict(ship=(160, 470), v0=(260, 0), fuel=1.0, planets=[FB], G=(737, 598), fin=dict(p=(400, 470), r=60.0, vmax=900.0))
ICE = dict(p=(520, 560), cls=0, ab='ice')
MG = dict(p=(640, 422), cls=0, ab='magnetar', spin=1, phase=3.5)
RIDE = dict(ship=(160, 470), v0=(260, 0), fuel=1.0, planets=[ICE, MG], G=(800, 640), fin=dict(p=(400, 470), r=60.0, vmax=900.0))
OBJ = [  # 이름, 배치, 추진 [A, B)(출발 기준), 비고
    ('fin_mag_arrive', MAG, (0, 0)),
    ('fin_mag_flip', dict(MAG, planets=[dict(FB, spin=-1)]), (0, 0)),
    ('fin_ride_ring', RIDE, (0, 0)),
    ('fin_ride_ring_off', dict(RIDE, planets=[ICE, dict(MG, item='ability_off')]), (0, 0)),
    ('fin_ride_removed', {k: v for k, v in RIDE.items() if k != 'fin'}, (0, 0)),
]


def obj():
    for nm, lay, (a, b) in OBJ + [('fin_mag_thrust%d' % a, MAG, (a, a + 60)) for a in (90,)]:
        o = sim24.run(lay, [a], [b], L=30, maxf=7300)
        c = int(o['res'][0]); f = int(o['fr'][0])
        ff = int(o['fin_f'][0])  # 엔진 finage = 엔진 결과 frame − 진입 frame(= fin_f − 1)
        print(nm, CODE.get(c, c), 'engine', eng_frames(c, f), 'fin_f', ff, 'finage', eng_frames(c, f) - (ff - 1) if ff >= 0 else -1,
              'mgrf', int(o['mgr_f'][0]), 'frost', int(o['frost_f'][0]), 'fuel', round(float(o['fuel'][0]), 3))


def cut_at_entry(B, fin_f):
    return np.where(fin_f >= 0, np.minimum(B, fin_f), B)


def ratio(nm, run_fn):
    """run_fn(cut) → (res, fin_f, 정보): cut = None(그대로) 또는 진입 프레임 배열(그 프레임부터 추진 끔)."""
    r0, ff, _ = run_fn(None)
    ent = ff >= 0
    r1, ff1, _ = run_fn(ff)
    win = (r1 == 1) & ent
    assert (ff1[ent] == ff[ent]).all(), '진입 프레임이 바뀜(진입 전 입력이 잘림)'
    codes = {CODE.get(int(k), int(k)): int(v) for k, v in zip(*np.unique(r1[ent & (r1 != 1)], return_counts=True))}
    print(f'{nm}: 진입 {int(ent.sum())} / 표 {len(ff)} · 입력 없이 Goal {int(win.sum())} = {100*win.sum()/max(ent.sum(), 1):.1f}% · 실패 {codes}'
          f' · (입력 그대로 Goal {int(((r0 == 1) & ent).sum())})', flush=True)
    return ent, win


S55 = json.loads('{"fuel":0.75,"ship":[100,780],"v0":[180,0],"wb":[0,0,1600,900],"vmax":410,"rail":[{"pts":[[220,780],[420,750],[560,640],[680,560]]}],"G":[1500,372],"GR":72.0,"charger":[[738,521]],"planets":[{"cls":0,"p":[879,308],"ab":"magnetar","spin":1,"phase":0.0},{"cls":1,"p":[1108,506]}],"star":[1308,396]}')
FIN_MAGS = [dict(cls=0, p=[1965, 463], ab='magnetar', spin=-1, phase=0.0), dict(cls=0, p=[2144, 244], ab='magnetar', spin=1, phase=0.0),
            dict(cls=0, p=[2367, 463], ab='magnetar', spin=-1, phase=0.0), dict(cls=0, p=[2532, 246], ab='magnetar', spin=1, phase=0.0)]


# T96g 새 피날레 무대(f55 seed 2 최고): 링 없는 자기장 행성(Small) 쌍 둘 지그재그, 바람 띠 없앰, Goal (2606,406), 맵 폭 2881.
FIN55 = dict(P=[dict(cls=0, p=[2008, 481], ab='mag', spin=-1), dict(cls=0, p=[2230, 289], ab='mag', spin=1),
                dict(cls=0, p=[2414, 492], ab='mag', spin=-1), dict(cls=0, p=[2561, 292], ab='mag', spin=1)], wind=[], G=[2606, 406], wb_x=2881)
FIN55_OLD = dict(P=FIN_MAGS, wind=[dict(p=[2450, 332], size=[200, 140], ang=-8.8, acc=120)], G=[2611, 361], wb_x=2832)  # T96d (마그네타)


def lay55(F=None):
    """stage55.md 배치 + 피날레(문 (1500,372) r72 → 길 → 피날레 기믹 → Goal). F 기본 = FIN55(T96g)."""
    F = F or FIN55
    lay = dict(S55, G=list(F['G']), planets=S55['planets'] + F['P'], wind=F['wind'],
               rail=S55['rail'] + [dict(pts=[[1488, 398], [1580, 402], [1680, 392], [1770, 372]])], wb=[0, 0, F['wb_x'], 900],
               fin=dict(p=[1500, 372], r=72.0, vmax=900.0))
    lay.pop('GR'); return lay


def chf55(lay, n1):
    """급유 프레임(링 끔, t96y.chf와 같음)."""
    s0 = sim24.SGR_STEP; sim24.SGR_STEP = 1e-6
    try: c = sim24.run(lay, np.zeros(len(n1), int), n1, L=0, maxf=600)['charge_f']
    finally: sim24.SGR_STEP = s0
    return np.where(c >= 0, c, sim24.run(lay, np.zeros(len(n1), int), n1, L=0, maxf=600, charger_on=False)['exit_f'] + 10)


def s55(F=None):
    lay = lay55(F)
    Ls = np.arange(0, 300, 2); N1s = np.arange(0, 46); N2s = np.arange(0, 46, 2); D2s = np.array([0, 10, 20, 30, 40])
    for it in (None, 'gravity_off'):
        l0 = dict(lay, planets=[dict(lay['planets'][0], item=it)] + lay['planets'][1:]) if it else lay
        c = chf55(l0, N1s)
        LL, I1, DD, NN = (v.ravel() for v in np.meshgrid(Ls, np.arange(len(N1s)), D2s, N2s, indexing='ij'))
        AA = c[I1] + 1 + DD; N1 = N1s[I1]; B2 = AA + NN

        def go(cut):
            b1 = N1 if cut is None else cut_at_entry(N1, cut); b2 = B2 if cut is None else cut_at_entry(B2, cut)
            o = sim24.run(l0, np.zeros(len(LL), int), b1, L=0, A2=AA, B2=b2, maxf=1600, shift=LL)
            return o['res'], o['fin_f'], o
        ratio('55 ' + (it or '기본'), go)


def s50(old=False):
    import t96e, t86c
    from t86g import with_L
    lay = lay50(FIN50_OLD if old else None)
    Ls = np.arange(0, 240, 2); N1, A2 = t86c.plans(96); a2 = np.where(A2 < 0, 5000, A2)
    for it in (None, 'giant'):
        l0 = dict(lay, planets=[dict(p, item='ability_off') if p.get('ab') == it else p for p in lay['planets']]) if it else lay
        L_ = np.repeat(Ls, len(N1)); n1 = np.tile(N1, len(Ls)); aa = np.tile(a2, len(Ls))

        def go(cut):
            res = []; ff = []
            for i, L in enumerate(Ls):
                s = slice(i*len(N1), (i+1)*len(N1))
                b1 = n1[s] if cut is None else cut_at_entry(n1[s], cut[s]); b2 = aa[s] + 900 if cut is None else cut_at_entry(aa[s] + 900, cut[s])
                o = sim24.run(with_L(l0, L), np.zeros(len(N1), int), b1, A2=aa[s], B2=b2, L=0, maxf=1600)
                res.append(o['res']); ff.append(o['fin_f'])
            return np.concatenate(res), np.concatenate(ff), None
        ratio('50 ' + (it or '기본'), go)




# ---- Stage 55 피날레 무대 다시(T96g): 마그네타 SGR 링이 이제 실패라 입력 없이 Goal ≈ 50% → 링 없는 자기장 행성으로 바꿔 탐색 ----
def sample55(n=4000, seed=0):
    """퍼즐 표(기본·중력 제거)에서 피날레에 들어간 원소를 뽑고 추진을 진입에서 자른다 + 저장 해법 셋. 반환 = [(item, L, N1, A2, B2)] 묶음 둘."""
    rng = np.random.default_rng(seed); lay = lay55(); out = {}
    Ls = np.arange(0, 300, 2); N1s = np.arange(0, 46); N2s = np.arange(0, 46, 2); D2s = np.array([0, 10, 20, 30, 40])
    for it in (None, 'gravity_off'):
        l0 = dict(lay, planets=[dict(lay['planets'][0], item=it)] + lay['planets'][1:]) if it else lay
        c = chf55(l0, N1s)
        LL, I1, DD, NN = (v.ravel() for v in np.meshgrid(Ls, np.arange(len(N1s)), D2s, N2s, indexing='ij'))
        AA = c[I1] + 1 + DD; N1 = N1s[I1]; B2 = AA + NN
        o = sim24.run(l0, np.zeros(len(LL), int), N1, L=0, A2=AA, B2=B2, maxf=1600, shift=LL)
        ent = np.flatnonzero(o['fin_f'] >= 0); ff = o['fin_f']
        k = rng.choice(ent, min(n, len(ent)), replace=False)
        S = [(int(LL[i]), int(min(N1[i], ff[i])), int(AA[i]), int(min(B2[i], ff[i]))) for i in k]
        out[it] = ([(200, 36, 155, 174), (200, 24, 189, 219)] if it is None else [(200, 45, 5000, 5000)]) + S
    return out


def run55(fin_pl, wind, G, S, trace=False, wb_x=2832):
    res = {}
    for it, rows in S.items():
        lay = dict(lay55(), G=list(G), wind=wind, wb=[0, 0, wb_x, 900])
        lay['planets'] = [dict(S55['planets'][0], item=it) if it else S55['planets'][0]] + S55['planets'][1:] + fin_pl
        a = np.array(rows); res[it] = sim24.run(lay, np.zeros(len(a), int), a[:, 1], L=0, A2=a[:, 2], B2=a[:, 3], maxf=1600, shift=a[:, 0], trace=trace)
    return res


def pick_goal(O, xmin, wb_x, rad=30.0):
    """궤적(끝나기 전)이 rad 안에 가장 많이 지나는 점(기준 = 저장 기본 해법 궤적 위, x > xmin)."""
    Ts = [np.asarray(o['tr'])[:, :2, :].transpose(0, 2, 1) for o in O.values()]  # (프레임, 원소, 2)
    m = max(len(t) for t in Ts); Ts = [np.concatenate([t, np.repeat(t[-1:], m - len(t), 0)]) for t in Ts]
    T = np.concatenate(Ts, 1)
    dn = np.concatenate([np.where(o['res'] != 0, o['fr'], 10**6) for o in O.values()])
    ref = T[:, 0]; best = (-1, None)
    for j in range(0, len(ref), 3):
        q = ref[j]
        if q[0] < xmin or q[0] > wb_x - 120 or not (80 < q[1] < 820): continue
        d = np.hypot(T[..., 0] - q[0], T[..., 1] - q[1]); d[np.arange(len(T))[:, None] > dn[None, :]] = 1e9
        c = int((d.min(0) < rad).sum())
        if c > best[0]: best = (c, q)
    return best


def f55(seed, cnt):
    cache = '_t96g_s55.json'  # 표본 캐시(지워도 됨)
    if os.path.exists(cache): S = {None if k == 'none' else k: v for k, v in json.load(open(cache)).items()}
    else: S = sample55(); json.dump({('none' if k is None else k): v for k, v in S.items()}, open(cache, 'w'))
    St = {k: v[:600] for k, v in S.items()}  # 궤적용 작은 표본(앞 = 저장 해법)
    rng = np.random.default_rng(seed); tot = sum(len(v) for v in S.values())
    for _ in range(cnt):
        x = 1770.0; P = []; s0 = rng.choice([-1, 1]); sp0 = int(rng.choice([-1, 1])); cls = int(rng.integers(0, 2)); npl = int(rng.integers(3, 6))
        for i in range(npl):
            x += rng.uniform(140, 240); side = s0*(1 if i % 2 == 0 else -1)
            P.append(dict(cls=cls, p=[round(x), round(372 + side*rng.uniform(60, 130) + rng.uniform(-30, 30))], ab='mag', spin=sp0*(1 if i % 2 == 0 else -1)))
        wind = []
        if rng.random() < 0.5:
            wi = int(rng.integers(0, npl - 1)); wx = (P[wi]['p'][0] + P[wi + 1]['p'][0])/2
            wind = [dict(p=[round(wx), 372 + round(rng.uniform(-60, 60))], size=[200, 140], ang=float(rng.uniform(-25, 25)), acc=120)]
        wb_x = round(x + 320)
        Ot = run55(P, wind, (-9999, 0), St, trace=True, wb_x=wb_x)
        c, q = pick_goal(Ot, P[-1]['p'][0] + 40, wb_x)
        if q is None or c < 0.85*sum(len(v) for v in St.values()): continue
        G = [round(float(q[0])), round(float(q[1]))]
        O = run55(P, wind, G, S, wb_x=wb_x)
        win = sum(int((o['res'] == 1).sum()) for o in O.values()); sol = [int(O[None]['res'][0]), int(O[None]['res'][1]), int(O['gravity_off']['res'][0])]
        print(f'{100*win/tot:.1f}', sol, json.dumps(dict(P=P, wind=wind, G=G, wb_x=wb_x)), flush=True)




# ---- Stage 50 피날레 무대 다시(T96g): 입력 없이 Goal 84.7%(옛 규칙에서도 84.8%) → 블루 제트 넷·Goal 국소 탐색 ----
J50 = [dict(cls=0, p=[1719, 166], ab='blue', dir=24.9), dict(cls=1, p=[1892, 315], ab='blue', dir=-58.9),
       dict(cls=1, p=[2023, 284], ab='blue', dir=-56.7), dict(cls=1, p=[2153, 67], ab='blue', dir=24.9)]
FIN50_OLD = dict(J=J50, G=[2170, 290], wb_x=2400)
FIN50 = dict(FIN50_OLD, E=[1230, 206])  # T96g: 피날레 길 입구만 (1168,210) → (1230,206)(문 중심 32 안, _t50d 격자 최고 중 해법 셋 WIN)


def lay50(F=None):
    import t96e
    F = F or FIN50
    lay = t96e.finlay(300); lay.pop('fin'); lay['fin'] = dict(p=[1200, 216], r=72.0, vmax=900.0)
    lay['G'] = list(F['G']); lay['planets'] = t96e.BASE['planets'] + F['J']; lay['wb'] = [0, 0, F['wb_x'], 900]
    if F.get('E'): lay['rail'] = [dict(pts=[list(F['E'])] + lay['rail'][0]['pts'][1:])]  # 피날레 길 입구(문 중심 34 안)
    return lay


def sample50(n=3000, seed=0):
    import t96e, t86c  # t96e가 env T86을 채운다
    from t86g import with_L
    rng = np.random.default_rng(seed); lay = lay50(FIN50_OLD); N1, A2 = t86c.plans(96); a2 = np.where(A2 < 0, 5000, A2); out = {}
    for it in (None, 'giant'):
        l0 = dict(lay, planets=[dict(p, item='ability_off') if p.get('ab') == it else p for p in lay['planets']]) if it else lay
        rows = []
        for L in range(0, 240, 6):
            o = sim24.run(with_L(l0, L), np.zeros(len(N1), int), N1, A2=a2, B2=a2 + 900, L=0, maxf=1600); ff = o['fin_f']
            rows += [(L, int(min(N1[i], ff[i])), int(a2[i]), int(min(a2[i] + 900, ff[i]))) for i in np.flatnonzero(ff >= 0)]
        k = rng.choice(len(rows), min(n, len(rows)), replace=False)
        sol = [(150, 80, 5000, 5000), (150, 0, 95, 995)] if it is None else [(20, 80, 5000, 5000)]
        out[it] = sol + [rows[i] for i in k]
    return out


def run50(F, S, trace=False):
    from t86g import with_L
    lay = lay50(F); res = {}
    for it, rows in S.items():
        l0 = dict(lay, planets=[dict(p, item='ability_off') if p.get('ab') == it else p for p in lay['planets']]) if it else lay
        a = np.array(rows); r = np.zeros(len(a), int); fr = np.zeros(len(a), int); trs = [None]*len(a)
        for L in np.unique(a[:, 0]):
            m = np.flatnonzero(a[:, 0] == L)
            o = sim24.run(with_L(l0, int(L)), np.zeros(len(m), int), a[m, 1], A2=a[m, 2], B2=a[m, 3], L=0, maxf=1600, trace=trace)
            r[m] = o['res']; fr[m] = o['fr']
            if trace:
                T = np.asarray(o['tr'])
                for j, i in enumerate(m): trs[i] = T[:, :, j]
        res[it] = dict(res=r, fr=fr, trs=trs)
    return res


def f50(seed, cnt, step=1.0):
    cache = '_t96g_s50.json'
    if os.path.exists(cache): S = {None if k == 'none' else k: v for k, v in json.load(open(cache)).items()}
    else: S = sample50(); json.dump({('none' if k is None else k): v for k, v in S.items()}, open(cache, 'w'))
    St = {k: v[:400] for k, v in S.items()}; tot = sum(len(v) for v in S.values())
    rng = np.random.default_rng(seed)
    for _ in range(cnt):
        J = [dict(j, p=[round(j['p'][0] + step*rng.uniform(-60, 60)), round(j['p'][1] + step*rng.uniform(-60, 60))],
                  dir=round(j['dir'] + step*rng.uniform(-15, 15), 1)) for j in J50]
        F = dict(J=J, G=[-9999, 0], wb_x=2400)
        Ot = run50(F, St, trace=True)
        O2 = {k: dict(tr=None, res=v['res'], fr=v['fr']) for k, v in Ot.items()}
        for k, v in Ot.items():  # pick_goal 형식(프레임, 5, 원소)으로
            m = max(len(t) for t in v['trs']); O2[k]['tr'] = np.stack([np.concatenate([t, np.repeat(t[-1:], m - len(t), 0)]) for t in v['trs']], -1)
        c, q = pick_goal(O2, max(j['p'][0] for j in J) - 200, 2400)
        if q is None or c < 0.85*sum(len(v) for v in St.values()): continue
        F['G'] = [round(float(q[0])), round(float(q[1]))]
        O = run50(F, S)
        win = sum(int((o['res'] == 1).sum()) for o in O.values()); sol = [int(O[None]['res'][0]), int(O[None]['res'][1]), int(O['giant']['res'][0])]
        print(f'{100*win/tot:.1f}', sol, json.dumps(F), flush=True)


if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'eq': eq(*(int(v) for v in sys.argv[2:4]))
    elif a == 'obj': obj()
    elif a == 's55': s55(FIN55_OLD if sys.argv[2:] == ['old'] else None)
    elif a == 's50': s50(sys.argv[2:] == ['old'])
    elif a == 'f55': f55(int(sys.argv[2]), int(sys.argv[3]))
    elif a == 'f50': f50(int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]) if len(sys.argv) > 4 else 1.0)
