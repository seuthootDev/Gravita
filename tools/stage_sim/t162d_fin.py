# T162d Stage 150 피날레 "무너지는 오르막"(손 안 댐, 은하수 길 없음 — 진짜 물리) 생성기(sim44 직접).
#  지도 2800x1000, 붕괴 블랙홀 (250,544) — 피날레 = x >= XF(층 1·2 길은 x < 1700). 피날레 진입(fin 원) 뒤 붕괴 나이 u = FU + (f − 진입)·RATE
#  (엔진 CollapseHole.finale_rate, T162d) → 영향권이 피날레 동안 오른쪽 끝까지 자라 마지막 오르막에서 우주선을 붙잡아 느리게 함.
#  흐름(체인 SEQ, 길을 따라 하나씩 놓음): ● 초가속 반사판(진입 퍼짐을 받아 속력 = 피날레 상한으로) → ▲ 강착류 띠(접선 ×3, 방향을 모음)
#   → 스윙바이 행성 → ▲ → ● … → Goal = 늦은 프레임(FMIN 넘어) 느려진 자리.
#  진입 묶음(층 3 출구가 아직 없어 넉넉히): 자리 ±DN px(진행 수직), 방향 ±DA 도, 속력 ±DS → 모두 Goal이어야 함.
#  기준: 묶음 Goal 100% · 비행 >= FMIN f(145 피날레 596f의 1.3배 = 775) · Goal 속력 VG0~VG1 · 피날레 최고 속력 대비 Goal 속력 <= SLOW
#   · 묶음 비행 시간 차 <= 10% · 요소 하나씩 빼면 기본 진입 Goal 0 · 요소 사이 >= 110px · 행성 영향권이 x < 1700에 안 닿음.
# python t162d_fin.py <seed> <secs> -> t162d_fin_<seed>.json   env: SEQ(기본 RWPWR) VF RATE KM FU DBG
import sys, os, json, time, math, copy, numpy as np, warnings
os.environ.setdefault('NUMBA_NUM_THREADS', '12')
import sim44 as M
warnings.simplefilter('ignore')
E = os.environ.get; W, H = 2800., 1000.; C = (250., 544.); XF = float(E('XF', 1760)); FAIL = {}; V_ = np.array
FMIN = int(E('FMIN', 775)); VG0, VG1 = float(E('VG0', 45)), float(E('VG1', 130)); SLOW = float(E('SLOW', .5))
DN, DA, DS = float(E('DN', 10)), float(E('DA', 4)), float(E('DS', 30)); GR = 26.
def no(t): FAIL[t] = FAIL.get(t, 0) + 1; return None
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def inbox(p, m=60): return XF + 20 < p[0] < W - m and m < p[1] < H - m
def lay(b, ent, els, G=None, drop=None):
    (ex, ey), th, sp = ent; o = dict(ship=(ex, ey), v0=(sp*math.cos(th), sp*math.sin(th)), wb=(0, 0, W, H), margin=140., vmax=b['VF'], fuel=1e-6,
        collapse=dict(p=C, age0=b['FU'], fin_u=b['FU'], rate=b['RATE'], kmax=b['KM']), fin=dict(p=(ex, ey), r=30., vmax=b['VF']), refl=[], wind=[], planets=[])
    for i, (k, e) in enumerate(els):
        if i == drop: continue
        e = {k_: v_ for k_, v_ in e.items() if k_ != '_k'}; k = e_k if (e_k := els[i][1].get('_k')) else k
        o[{'R': 'refl', 'W': 'wind', 'P': 'planets'}[k]].append(copy.deepcopy(e))
    if G is not None: o.update(G=tuple(G), GR=GR)
    return o
def ens(b):  # 진입 묶음: 기본 + 자리·방향·속력 흔들기
    (ex, ey), th, sp = b['E']; n = (-math.sin(th), math.cos(th)); out = []
    for dn in (0., -DN, DN):
        for da in (0., -DA, DA):
            for ds in ((0., -DS, DS) if dn == 0 and da == 0 else (0.,)):
                out.append(((ex + n[0]*dn, ey + n[1]*dn), th + math.radians(da), sp + ds))
    return out
def fly(b, ents, els, maxf=1500, G=None, drop=None):
    R = []
    for en in ents:
        q = M.run(lay(b, en, els, G, drop), [0], [0], L=0, maxf=maxf, trace=True)
        T = V_([(a[0][0], a[1][0]) for a in q['tr']]); R.append((int(q['res'][0]), int(q['fr'][0]), T))
    return R
def heading(T, f): d = T[min(f + 2, len(T) - 1)] - T[max(f - 2, 0)]; return d/(np.hypot(*d) + 1e-9)
def place(r, kind, p, d_in):
    if kind == 'X':  # 마지막 오르막: 블랙홀 반대쪽으로 쏘아 올림(초가속 반사판 또는 강착류 띠) -> 붕괴가 붙잡아 느려짐
        aw = math.atan2(p[1] - C[1], p[0] - C[0]) + math.radians(r.uniform(-25, 25)); d_out = V_([math.cos(aw), math.sin(aw)])
        if r.random() < .5:
            nv = d_out - d_in
            if np.hypot(*nv) < .3: return None
            return dict(p=rd(p), ang=round(math.atan2(nv[0], -nv[1]), 4), len=float(round(r.uniform(110, 140))), boost=True, hyper=True, _k='R')
        ln = float(round(r.uniform(220, 340))); return dict(p=rd(p + d_in*ln*.45), size=[ln, float(round(r.uniform(70, 100)))], ang=round(math.degrees(aw), 2), hyper=True, bend=float(round(r.uniform(300, 600))), _k='W')
    if kind == 'R':  # 튕긴 방향 = 들어온 방향에서 50~150도 꺾음
        tw = math.atan2(d_in[1], d_in[0]) + r.choice([-1, 1])*math.radians(r.uniform(50, 150)); d_out = V_([math.cos(tw), math.sin(tw)])
        nv = d_out - d_in; sa = math.atan2(nv[0], -nv[1])
        return dict(p=rd(p), ang=round(sa, 4), len=float(round(r.uniform(110, 140))), boost=True, hyper=True)
    if kind == 'W':  # 띠 가운데 = 길 앞쪽, 방향 = 진행 ±30도
        a = math.atan2(d_in[1], d_in[0]) + math.radians(r.uniform(-30, 30)); ln = float(round(r.uniform(220, 340)))
        c = p + d_in*ln*.45; return dict(p=rd(c), size=[ln, float(round(r.uniform(70, 100)))], ang=round(math.degrees(a), 2), hyper=True, bend=float(round(r.uniform(300, 600))))
    cls = int(r.choice([1, 2])); Rr = M.PLANET[cls][0]; nrm = V_([-d_in[1], d_in[0]])*r.choice([-1, 1])
    return dict(p=rd(p + nrm*(Rr + r.uniform(45, 130)) + d_in*r.uniform(40, 160)), cls=cls)
def ok_el(kind, e, els):
    p = e['p']
    if not inbox(p, 70): return False
    if kind == 'P' and p[0] - M.PLANET[e['cls']][1] - M.PLANET[e['cls']][0] < 1720: return False  # 층 1·2에 중력 안 닿게
    return all(dist(p, e2['p']) > 110 + (M.PLANET[e2['cls']][0] if k2 == 'P' else 0) + (M.PLANET[e['cls']][0] if kind == 'P' else 0) for k2, e2 in els)
def alive_until(R, f):  # 묶음 모두 f 프레임까지 살아 있고 피날레 칸 안
    for res, fr, T in R:
        if res != 0 and fr < f: return False
        if len(T) <= f or not inbox(T[min(f, len(T) - 1)], 30): return False
    return True
def spread(R, f): P = V_([T[min(f, len(T) - 1)] for _, _, T in R]); return float(np.hypot(*(P - P.mean(0)).T).max())
def chain(r, b, seq):
    ents = ens(b); els = []; f0 = 0; NMAX = int(E('NMAX', 9))
    for i_ in range(NMAX):
        if els and els[-1][0] == 'X': break
        kind = 'X' if (i_ >= len(seq) and f0 >= FMIN - int(E('TAIL', 300))) or i_ == NMAX - 1 else seq[i_ % len(seq)]
        R0 = fly(b, ents[:1], els)[0]; T = R0[2]; best = None
        for _ in range(int(E('NT', 30))):
            lo = f0 + (15 if not els else 25); hi = min(len(T) - 2, f0 + 150)
            if hi <= lo: break
            f = int(r.integers(lo, hi)); p = T[f]
            if not inbox(p, 80): continue
            e = place(r, kind, p, heading(T, f))
            if e is None or not ok_el(kind, e, els): no('el'); continue
            R = fly(b, ents, els + [(kind, e)]); fe = f + int(E('LOOK', 110))
            if not alive_until(R, fe): no('die' + kind); continue
            sc = spread(R, fe)
            if best is None or sc < best[0]: best = (sc, e, f)
        if best is None: return no('step' + kind)
        els.append((kind, best[1])); f0 = best[2]; b['_f0'] = f0
        if E('DBG') or kind == 'X': print(' +', kind, best[1]['p'], 'f', best[2], 'spread', round(best[0], 1), flush=True)
    return els
def goal_of(b, els):
    ents = ens(b); R = fly(b, ents, els, maxf=2200); T = R[0][2]; v = np.hypot(*np.diff(T, axis=0).T)*60
    if len(T) < FMIN + 10: return no('short')
    vpk = float(v.max())
    for f in range(max(FMIN, b.get('_f0', 0) + 30), len(T) - 2, 5):
        p = T[f]
        if not inbox(p, 60) or p[0] < float(E('GX', 2150)): continue
        if not (VG0 <= v[f] <= VG1) or v[f] > SLOW*vpk: continue
        Rg = fly(b, ents, els, maxf=2200, G=p)
        if not all(res == 1 for res, _, _ in Rg): continue
        frs = V_([fr for _, fr, _ in Rg]);
        if (frs.max() - frs.min()) > .1*frs.mean(): no('gt'); continue
        vg = []
        for res, fr, Tg in Rg: vv = np.hypot(*np.diff(Tg, axis=0).T)*60; vg.append(float(vv[-2]) if len(vv) > 2 else 0.)
        if min(vg) < VG0 - 5: no('gv'); continue
        nec = [int(fly(b, ents[:1], els, maxf=2200, G=p, drop=i)[0][0] == 1) for i in range(len(els))]
        if any(nec): no('nec'); continue
        return dict(G=rd(p), fr=int(frs.mean()), frs=[int(frs.min()), int(frs.max())], vg=[round(min(vg), 1), round(max(vg), 1)], vpk=round(vpk, 1))
    return no('goal')
def gen(seed, secs):
    r = np.random.default_rng(seed); t0 = time.time(); out = []
    while time.time() - t0 < secs:
        b = dict(VF=float(round(r.uniform(*map(float, E('VFR', '230,300').split(','))))), RATE=float(r.choice([float(x) for x in E('RATES', '8,10,12').split(',')])),
                 KM=float(r.choice([float(x) for x in E('KMS', '3,3.5,4').split(',')])), FU=float(E('FU', 28)))
        ex = XF + 10; ey = float(round(r.uniform(250, 800))); th = math.radians(r.uniform(-50, 50)); b['E'] = ((ex, ey), th, b['VF'])
        seq = E('SEQ', 'RWPWR')
        if E('DBG'): print('try', b, seq, flush=True)
        els = chain(r, b, seq)
        if not els: continue
        g = goal_of(b, els)
        if not g: continue
        b['els'] = els; b['_g'] = g; out.append(b); print('ok', len(out), {k: b[k] for k in ('VF', 'RATE', 'KM')}, g, flush=True)
        json.dump(out, open(f't162d_fin_{seed}.json', 'w'), indent=0)
    print('FAIL', dict(sorted(FAIL.items(), key=lambda x: -x[1])), flush=True); return out
if __name__ == '__main__':
    gen(int(sys.argv[1]), float(sys.argv[2]))
