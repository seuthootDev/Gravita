# T147j Stage 130 전체 배치: 퍼즐 t147j_c.json({l, S}) + 불안정 웜홀(A1 → 피날레, B1 = 막다른 곳) + 은하수 길 + 자기꼬리 셋 + 둘째 불안정 웜홀(A2 → Goal, B2 = 막다른 곳).
# 피날레 = t147j_place.json[PLACE]. 평가 python t147j_lay.py [번호]
import json, copy, math, os, sys, numpy as np, t147j_g as g
WM = 2160; TINY = 40.
def load(): c = json.load(open('t147j_c.json')); return c['l'], c['S'], c
def base(l=None, F=None, B1=None, ph2=None, storms=None):
    l0, S, c = load() if l is None else (l, None, {})
    l = copy.deepcopy(l0); F = F or c.get('F'); B1 = B1 or c.get('B1'); ph2 = c.get('ph2', 0) if ph2 is None else ph2; storms = c.get('storms', []) if storms is None else storms
    w = l.pop('w'); U1 = l.pop('G'); ph = l.pop('ph'); X = lambda p: dict(p=p, partner=-1, exit=True, off=(0., 0.))
    l['worm'] = [dict(p=w[0], partner=1, off=(0., 0.)), dict(p=w[1], partner=0, off=(0., 0.)), dict(p=U1, partner=3, alt=4, off=(0., 0.), ph=ph), X(F['A1']), X(B1), dict(p=F['U2'], partner=6, alt=7, off=(0., 0.), ph=ph2), X(F['A2']), X(F['B2'])]
    l['nP'] = len(l['planets']); l['planets'] += copy.deepcopy(F['pl']); l['rail'] = [dict(pts=F['rail'])]; l['fin'] = dict(p=F['A1'], r=40., vmax=F['v']); l['G'] = F['G']; l['wb'] = (0, 0, WM, 756)
    if storms: l['storm'] = [dict(p=p, r=40.) for p in storms]
    return l
def run(l, X, maxf=1900, **kw): return g.F.run({k: v for k, v in l.items() if k != 'nP'}, *X, maxf=maxf, **kw)
def full(l, X, maxf=1900, m=8, **kw):   # L 묶음으로 나눠 {res, fr, warped, ...} 행렬
    P = [run(l, g.fl_([x] + X[1:]), maxf, **kw) for x in np.array_split(X[0], m)]; return {k: np.concatenate([p[k] for p in P]).reshape(len(X[0]), -1) for k in ('res', 'fr', 'warped', 'fin_f', 'got', 'used', 'fuel')}
def fine_X(l, S, nL=120, m=900, seed=11):
    r = np.random.default_rng(seed); T = int(round(l['fuel']*60)); h = m//2; I = lambda a, b, n: r.integers(max(0, a), b, n)
    return [np.arange(nL)*(3600//nL) + np.arange(nL)*7 % (3600//nL), np.r_[I(0, 200, h), I(S[1]-45, S[1]+60, h)], I(3, T+1, m), np.r_[I(0, 320, h), I(S[3]-70, S[3]+70, h)], I(3, T+1, m)]
def pick_b1(l, F, S):   # B1: 드는 때가 B인 입력이 Goal·입구에 안 닿고 곧 끝나는 자리
    X = fine_X(l, S, 90, 500, 3); r = np.random.default_rng(1); P = [q['p'] for q in l['planets']] + list(l['w']) + [l['G']]; Q = [q['p'] for q in F['pl']] + [F['A1'], F['U2'], F['A2'], F['B2'], F['G']]; C = []
    q0 = g.go(l, g.fl_(X)); k = np.where(q0['w0'] & ~q0['w'])[0][:400]; Y = [a[k] for a in g.fl_(X)]; print('B entries', len(k)); PT = g.xy(l, S)[1][:, :2]
    for _ in range(170):
        b = g.rd((r.uniform(60, 2100), r.uniform(50, 706)))
        if min(g.dist(b, p) for p in P) < 150 or np.hypot(*(PT - b).T).min() < 60 or min(g.dist(b, p) for p in Q) < 110: continue
        q = run(base(l, F, b, 0), Y, 1700); ok_ = np.isin(q['res'], (2, 4, 6)); C.append((float(ok_.mean()) - 3*float((q['res'] == 1).mean()) - .5*float((q['warped'] > 2).mean()) - float(np.where(q['res'] > 0, q['fr'] - (q0['fr'][k]), 900).mean())/900, b, round(float(ok_.mean()), 3), int((q['res'] == 1).sum())))
    C.sort(reverse=True); return C
if __name__ == '__main__':
    l = base(); l0, S, c = load(); X = fine_X(l0, S); q0 = g.go(l0, g.fl_(X)); w0 = q0['w'].reshape(len(X[0]), -1); q = full(l, X); w = q['res'] == 1
    print('puzzle A', int(w0.sum()), 'full wins', int(w.sum()), 'both', round(float((w & w0).sum()/w0.sum()), 3), 'full only', int((w & ~w0).sum()), 'fail of A', dict(zip(*[x.tolist() for x in np.unique(q['res'][w0 & ~w], return_counts=True)])), 'Lw', round(float(w.any(1).mean()), 3), 'dens', round(float(w.sum()/w.any(1).sum()/w.shape[1]), 4), 'warps', dict(zip(*[x.tolist() for x in np.unique(q['warped'][w], return_counts=True)])), 'fin of entries', round(float((w & (q['fin_f'] > 0)).sum()/max(1, (q['fin_f'] > 0).sum())), 3))
    o = run(l, [[s] for s in S], 2400); print('S', S, 'res', o['res'], o['fr'], 'used', o['used'], 'bands', g.bands(l0, S, lambda X: run(l, X)['res'] == 1))
