# T158d 다섯째 바퀴(INBOX 2026-12-26 22:45 (C)): 강화 TGF를 뺀 층 3 후보를 웜홀 입구·출구·ph·Goal만 흔들어 세 층을 함께 맞춤.
#  점수 = 층 1 창(L 1f)·띠 >= 6 · 층 2 창(거친)·방치 0 · 층 3 창(고운 L 2·A 5·N 2) 15~22% · 층 3 방치 0 · 층 3 이긴 칸 중 웜홀 지난 몫 >= 0.8(판단 ⑤).
#  필요성 거름(● 없이·▲ 없이·웜홀 없이)은 참고만(22:45) — 점수에 안 넣음.
# python t158d_t3.py <seed> <secs>   env IN(기본 t158d_nm41.json) IX -> t158d_t3_<seed>.json (점수 순 3개)
import sys, json, time, copy, os, numpy as np, t158d_g as g, t158d_g3 as g3
seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed)
l0 = copy.deepcopy(json.load(open(os.environ.get('IN', 't158d_nm41.json')))[int(os.environ.get('IX', 0))]); l0['L3']['planets'] = []
Am = l0['_nm'][4] if '_nm' in l0 else l0['_i']['Am']; LW = np.arange(0, g.PER)
def grid3w(l, sL=2, sA=5, sN=2):
    t = g.tk(l, 3); Ls = np.arange(0, g.PER, sL); As = np.arange(0, Am, sA); Ns = np.r_[0, np.arange(3, t + 1, sN)]
    LL, AA, NN = [x.ravel() for x in np.meshgrid(Ls, As, Ns, indexing='ij')]; q = g.go(l, [LL, AA, NN], 3, 1100)
    return (q['res'] == 1).reshape(len(Ls), len(As), len(Ns)), np.asarray(q['warped']).astype(bool).reshape(len(Ls), len(As), len(Ns))
def score(l):
    w1f = g.sweep(l, Ls=g.L1)['res'] == 17; w1 = g.window(w1f); b1 = g.bands(w1f)
    s = 4*g.wd(w1) + (0 if b1 and b1[0] >= 6 else .3)
    G2 = g.grid2(l, sL=8, sA=8, sN=4); w2 = float(G2.any(axis=(1, 2)).mean()); id2 = int((g.sweep(l, 2, 1400, Ls=g.LS)['res'] == 17).sum())
    s += 4*g.wd(w2) + .1*id2
    if s > .6: return s + 2, dict(w1=round(w1, 3), b1=b1[:2], w2=round(w2, 3))
    id3 = int((g.go(l, [LW, 0, 0], 3, 1100)['res'] == 1).sum()); G3, Wp = grid3w(l); n = int(G3.sum()); w3 = float(G3.any(axis=(1, 2)).mean())
    ws = float(Wp[G3].mean()) if n else 0.
    s += 4*g.wd(w3) + .1*id3 + max(0, .8 - ws) + (1 if n == 0 else 0)
    return s, dict(w1=round(w1, 3), b1=b1[:2], w2=round(w2, 3), id2=id2, w3=round(w3, 3), id3=id3, ws=round(ws, 2), n=n)
def ok_pos(l):
    W = l['L3']['worm']; E = [l['sun'][0]['p'], l['EA']['refl'][0]['p'], l['ship'], l['planets'][0]['p'], l['smbh'][0]['p'], l['HA'], l['HB']] + [t['p'] for t in l['turret']]
    for p in [w['p'] for w in W]:
        if not g.inb(p, 80) or min(g.dist(p, e) for e in E) < 130: return False
    if not g.inb(l['G'], 70): return False
    return g.dist(W[0]['p'], W[1]['p']) > 300 and g.dist(W[0]['p'], W[2]['p']) > 300 and g.dist(W[1]['p'], W[2]['p']) > 400 and min(g.dist(l['G'], w['p']) for w in W) > 140
print('ok0', ok_pos(l0)); s0, i0 = score(l0); best = [(s0, i0, l0)]; print('start', round(s0, 3), i0, flush=True); t0 = time.time()
while time.time() - t0 < secs:
    l = copy.deepcopy(best[min(len(best) - 1, int(r.integers(0, 3)))][2]); k = int(r.integers(0, 6)); W = l['L3']['worm']
    if k == 0: l['G'] = g.rd(np.array(l['G']) + r.normal(0, 35, 2))
    elif k in (1, 2): W[0]['p'] = g.rd(np.array(W[0]['p']) + r.normal(0, 30, 2))
    elif k == 3: W[1]['p'] = g.rd(np.array(W[1]['p']) + r.normal(0, 40, 2))
    elif k == 4: W[2]['p'] = g.rd(np.array(W[2]['p']) + r.normal(0, 60, 2))
    else: W[0]['ph'] = int(r.integers(0, 240))
    if not ok_pos(l): continue
    s, i = score(l)
    if s < best[-1][0] or len(best) < 3:
        best = sorted(best + [(s, i, l)], key=lambda z: z[0])[:3]; print(round(time.time() - t0), round(s, 3), i, 'G', l['G'], 'W', [w['p'] for w in W], W[0]['ph'], flush=True)
        json.dump([dict(b[2], _i=dict(l0.get('_i', {}), Am=Am, **b[1])) for b in best], open(f't158d_t3_{seed}.json', 'w'), indent=0)
    if best[0][0] == 0: break
print('best', round(best[0][0], 3), best[0][1])
