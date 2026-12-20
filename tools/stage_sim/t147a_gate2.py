# T147a 출발 문 탐색 2: 배치·해법(_c) 고정, 빙결탄 포대·소행성 흐름만 바꿔 고운 L(2f) 좋은 창 15~38% · 포대 무효 창 ≥ 2배(지름길).
# python t147a_gate2.py <lay.json> <seed> <secs> → t147a_gate2_<seed>.json
import sys, os, json, time, copy, numpy as np, sim40, t147a_g as S
l0 = json.load(open(sys.argv[1])); c = l0['_c']; seed = int(sys.argv[2]); secs = float(sys.argv[3]); r = np.random.default_rng(seed)
A1s = np.arange(0, 121, 6); N1s = np.arange(max(4, c[1] - 8), c[1] + 9, 4); Gs = np.arange(max(0, c[2] - 40), c[2] + 41, 10); N2s = np.arange(max(3, c[3] - 6), c[3] + 7, 3)
g = np.array(np.meshgrid(A1s, N1s, Gs, N2s, indexing='ij')).reshape(4, -1)
def frac(l, step=2):
    n = 0; Ls = range(0, S.PER, step)
    for L in Ls:
        A = L + g[0]; B = A + g[1]; A2 = B + g[2]; B2 = A2 + g[3]
        q = sim40.run(l, A, B, A2=A2, B2=B2, L=L, maxf=L + 700)
        n += bool(((q['res'] == 1) & (q['jet_f'] > 0) & (q['charge_f'] >= 0) & (q['frost_f'] > 0)).any())
    return n/len(Ls)
base = copy.deepcopy(l0); base['turret'] = []; base['ast'] = []
q0, x0 = S.tr(base, 999, 0, maxf=200)
pj = np.array(base['planets'][0]['p'])
kk = [k for k in range(4, len(x0)) if 130 < x0[k][0] < pj[0] - 70]
best = []; t0 = time.time(); n = 0
while time.time() - t0 < secs:
    n += 1; l = copy.deepcopy(base)
    kt = int(r.choice([k for k in kk if k <= int(os.environ.get('KTMAX', 22))]))
    pt_, _ = S.perp_pt(x0, kt, S.side(r)*S.U(r, float(os.environ.get('TO0', 110)), 230))
    if not S.inside(pt_, 30) or not S.far(l, pt_, 120): continue
    aim = np.degrees(np.arctan2(*(x0[kt] - pt_)[::-1])) + S.U(r, -float(os.environ.get('AIMD', 15)), float(os.environ.get('AIMD', 15)))
    reach = float(np.hypot(*(x0[kt] - pt_))) + S.U(r, 60, 160)
    l['turret'] = [dict(kind='freeze', p=(round(float(pt_[0]), 1), round(float(pt_[1]), 1)), aim=round(float(aim), 1), reach=round(reach, 1),
                        period=120, phase=round(S.U(r, 0, 2.0), 3))]
    os.environ['SP'] = '1.0'
    kz = [k for k in kk if kt + 2 <= k <= kt + 25 and k <= int(os.environ.get('KTMAX', 22)) + 12]
    if not kz: continue
    l['ast'] = S.stream(x0, int(r.choice(kz)), r, S.W_, S.H_)
    w = frac(l)
    if w < 0.15 or w > 0.38: print('w', w, flush=True); continue
    wt = frac(S.variant(l, 'tu_off'))
    s = dict(Lw=round(w, 3), tu=round(wt, 3), SP=os.environ['SP']); s['score'] = float(min(wt/w, 3) * (1 - abs(w - 0.28)))
    print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score'])
    o = [(s_, {**l_, '_c': c}) for s_, l_ in best[:8]]; json.dump(o, open(f't147a_gate2_{seed}.json', 'w'), default=float)
print('tries', n, 'sec', round(time.time() - t0))
