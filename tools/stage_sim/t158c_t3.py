# T158c 셋째 바퀴(INBOX 2026-12-26 22:45: 필요성 거름은 참고만): 층 3 후보 t158c_l3_1.json[0]에서 Goal·강화 TGF(자리·위상)만 흔들어
#  창 15~22% · 강화 TGF 관여(원본으로 바꾸면 이긴 칸 바뀜) >= 0.3 · 출구 뒤 밀기 시작(링 판단 ⑤) >= 0.8 · 방치 0 을 맞춤.
# python t158c_t3.py <seed> <secs> -> t158c_t3_<seed>.json (점수 순)
import sys, json, time, copy, numpy as np, t158c_g as g, t158c_g3 as g3
seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed)
import os
l0 = json.load(open(os.environ.get('IN','t158c_l3_1.json')))[int(os.environ.get('IX',0))]; Am = l0['_i']['Am']; LW = np.arange(0, g.PER, 4)
def kexit(l, Ls):
    q = g.go(l, [Ls, 0, 0], 3, 900, trace=True); tr = q['tr']; ex = l['WO'][1]; k = np.full(len(Ls), 10**6)
    X = np.array([t[0] for t in tr]); Y = np.array([t[1] for t in tr]); m = (abs(X - ex[0]) < 24) & (abs(Y - ex[1]) < 24)
    for j in range(len(Ls)):
        z = np.nonzero(m[:, j])[0]
        if len(z): k[j] = z[0]
    return k
def score(l):
    if (g.go(l, [LW, 0, 0], 3, 1100)['res'] == 1).any(): return 9, {}
    G, Ls, As, Ns = g3.grid3(l, Am, sA=6, sN=3); n = int(G.sum()); w = float(G.any(axis=(1, 2)).mean())
    if n == 0: return 9, {}
    G0 = g3.grid3(l, Am, sA=6, sN=3, off=(('planets', 2),))[0]; it = float((G ^ G0).sum())/n
    k = kexit(l, Ls); idx = np.argwhere(G); af = float(np.mean([As[a] >= k[i] for i, a, _ in idx]))
    s = g.wd(w)*4 + max(0, .3 - it) + max(0, .8 - af)
    return s, dict(w=round(w, 3), it=round(it, 2), af=round(af, 2), n=n)
best = [(score(l0)[0], score(l0)[1], l0)]; print('start', best[0][:2], flush=True); t0 = time.time()
while time.time() - t0 < secs:
    l = copy.deepcopy(best[min(len(best) - 1, int(r.integers(0, 3)))][2]); k = r.integers(0, 5)
    if k == 0: l['G'] = g.rd(np.array(l['G']) + r.normal(0, 40, 2))
    elif k == 1: l['planets'][2]['p'] = g.rd(np.array(l['planets'][2]['p']) + r.normal(0, 40, 2))
    elif k >= 3: l['WO'][0] = g.rd(np.array(l['WO'][0]) + r.normal(0, 15, 2))
    else: l['planets'][2]['phase'] = round(float(r.uniform(0, 4)), 3)
    if not (g.inb(l['G'], 70) and g.inb(l['planets'][2]['p'], 80)): continue
    if any(g.dist(l['planets'][2]['p'], p['p']) < 250 for p in l['planets'][:2]) or g.dist(l['G'], l['WO'][1]) < 160: continue
    s, i = score(l)
    if s < best[-1][0] or len(best) < 3:
        best = sorted(best + [(s, i, l)], key=lambda z: z[0])[:3]; print(round(time.time() - t0), round(s, 3), i, l['G'], l['planets'][2]['p'], l['planets'][2]['phase'], flush=True)
        json.dump([dict(b[2], _i=dict(l0['_i'], **b[1])) for b in best], open(f't158c_t3_{seed}.json', 'w'), indent=0)
    if best[0][0] == 0: break
print('best', best[0][:2])
