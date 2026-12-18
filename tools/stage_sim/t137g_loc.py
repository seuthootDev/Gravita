# T137g 국소 탐색: 설치·TGF 위상, 용암 자리·Goal·TGF 자리를 조금 흔들어 evals 점수 × 용암 관여(lava_off 새 승리)로 고름.
#  방치 WIN(모든 L 0..719)이면 버림. python t137g_loc.py <in.json> <seed> <secs> <out.json>
import sys, os, json, time, copy, numpy as np
import t137g_g as S
l0 = json.load(open(sys.argv[1])); r = np.random.default_rng(int(sys.argv[2])); secs = float(sys.argv[3]); out = sys.argv[4]
def jit(p, s): return (float(p[0] + r.normal(0, s)), float(p[1] + r.normal(0, s)))
def lav(l, s):
    W = S.lattice(l)[1]['res'] == 1; W2 = S.lattice(S.variant(l, 'lava_off'))[1]['res'] == 1
    return round(float((W2 & ~W).sum()/max(s['G'], 1)), 3)
import sim35
SOL = [int(x) for x in os.environ.get('SOL', '188,110,20').split(',')]
def band(l, c):  # c = (L, A, N) 둘레 고운 격자 → robust 식 띠(시작만·끝만·L만) 최솟값이 가장 큰 칸
    L0, A0, N0 = c; R = 10; LS = range(max(0, L0 - R), L0 + R + 1); AS = np.arange(max(0, A0 - R), A0 + R + 1); NS = np.arange(max(1, N0 - R), N0 + R + 1)
    a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel(); St = set()
    for L in LS:
        q = sim35.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + 1800); w = (np.asarray(q['res']) == 1) & (np.asarray(q['wind_f']) > 0) & (np.asarray(q['cloud_f']) > 0)
        for j in np.where(w)[0]: St.add((L, L + int(a[j]), L + int(a[j]) + int(n[j])))
    def bw(c, dv):
        w = 1
        for sg in (1, -1):
            k = 1
            while tuple(c[j] + sg*k*dv[j] for j in range(3)) in St: k += 1
            w += k - 1
        return w
    best = (0, c)
    for x in St:
        m = min(bw(x, (0, 1, 1)), bw(x, (0, 0, 1)), min(bw(x, (1, 1, 1)), 20))
        if m > best[0]: best = (m, (x[0], x[1] - x[0], x[2] - x[1]))
    return best
def tot(l):
    s = S.evals(l)
    if not s or s['score'] <= 0: return 0, s
    s['lnew'] = lav(l, s); b, c = band(l, SOL); s['band'] = b; s['sol'] = c
    return s['score']*(0.4 + min(1.0, s['lnew']/0.1))*min(1.0, b/8)**2, s
sc, s0 = tot(l0); idle0 = S.idle_any(l0); best = (sc if not idle0 else sc*0.01, l0, s0); print('start', round(sc, 3), idle0, s0, flush=True); t0 = time.time()
while time.time() - t0 < secs:
    l = copy.deepcopy(best[1]); k = r.integers(0, 8)
    if k == 0: l['turret'][0]['phase'] = round(float(r.uniform(0, 12)), 2)
    elif k == 1: l['planets'][0]['phase'] = round(float(r.uniform(0, 4)), 4)
    elif k == 2: l['planets'][1]['p'] = jit(l['planets'][1]['p'], 14)
    elif k == 3: l['G'] = jit(l['G'], 15)
    elif k == 4: l['planets'][0]['p'] = jit(l['planets'][0]['p'], float(os.environ.get('TJ', 6)))
    elif k == 5: l['planets'][1]['p'] = jit(l['planets'][1]['p'], 30)
    elif k == 6: l['G'] = jit(l['G'], 40)
    else: l['v0'] = (round(l['v0'][0] + float(r.normal(0, 4)), 2), l['v0'][1])
    if S.idle_any(l): continue
    sc, s = tot(l)
    if sc > best[0]:
        best = (sc, l, s); SOL[:] = list(s['sol']); print(round(time.time() - t0), round(sc, 3), s, flush=True); json.dump(l, open(out, 'w'), default=float)
print('done', best[2])
