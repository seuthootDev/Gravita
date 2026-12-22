# T152e Stage 135 전체 배치(4바퀴): 퍼즐 t152e_c.json(= t152e_p_402.json[0], S L 213)(웜홀 입구 = 퍼즐 G) + 피날레 t152e_rail_1.json[0](거성 자리 SUN).
# 웜홀 = 입구(퍼즐 G) → 출구 전용(길 첫 점), 피날레 영역 = 출구(r 40, vmax = 길 v). Goal = 거성 + 길 G.
# python t152e_lay.py [sx sy] → 기본 해법·넓은 표본(퍼즐만 vs 전체)·전체에서만 이김(샛길)·거성 끔/무효
import sys, json, copy, time, numpy as np, t152e_g as g
WM = 2160
def load(cf='t152e_c.json', rf='t152e_rail_1.json', j=0):
    c = json.load(open(cf)); R = json.load(open(rf))[j]; return c['l'], c['S'], R
def full(l, R, sun, ph=0.0):
    l = copy.deepcopy(l); A = lambda p: (round(sun[0] + p[0], 1), round(sun[1] + p[1], 1)); E = A(R['rail'][0]); U = tuple(l.pop('G'))
    l['worm'] = [dict(p=U, partner=1, off=(0., 0.)), dict(p=E, partner=-1, exit=True, off=(0., 0.))]
    l['rail'] = [dict(pts=[A(p) for p in R['rail']])]; l['fin'] = dict(p=E, r=40., vmax=R['v']); l['sun'] = [dict(p=tuple(sun), strong=True, phase=ph)]
    l['G'] = A(R['G']); l['wb'] = (0, 0, WM, 756); return l
def wideX(l, M=1000, seed=3):
    r = np.random.default_rng(seed); t = int(round(l['fuel']*60)); n1 = r.integers(2, t + 1, M)
    return [np.arange(0, 720, 4), r.integers(0, 151, M), n1, r.integers(0, 221, M), np.maximum(0, (r.random(M)*(t - n1 + 1)).astype(int))]
def report(l, S, X, tag=''):  # 전체 배치에서 잼: 창·fz·밀기 빼기·방치·끔 비교·피날레 든 것 중 Goal
    q = g.go(l, g.fl_(X), 2000); w = (q['res'] == 1).reshape(len(X[0]), -1); A = w.any(1); ff = (q['fin_f'] > 0).reshape(w.shape)
    o = dict(win=round(float(A.mean()), 3), n=int(w.sum()), fz=round(float((q['frz_n'].reshape(w.shape)[w] > 0).mean()), 3), fin=round(float(w[ff].mean()), 3))
    for nm, k in (('d1', 2), ('d2', 4)): o[nm] = round(float(((g.res(l, g.z(X, k), maxf=2000) == 1).any(1) & A).sum()/max(1, A.sum())), 3)
    for nm, k in g.CH + [('sun', ('sun', 0))]:
        w2 = g.res(g.off(l, k), X, maxf=2000) == 1; o[nm] = (round(float((w & ~w2).sum()/w.sum()), 2), round(float((w2 & ~w).sum()/w.sum()), 2), round(float(w2.any(1).mean()), 3))
    o['idle'] = int((g.go(l, (np.arange(0, 720, 2), 0, 0, 0, 0), 2000)['res'] == 1).sum()); return o
if __name__ == '__main__':
    l0, S, R = load(); sun = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 else tuple(json.load(open('t152e_c.json'))['sun']); t0 = time.time()
    l = full(l0, R, sun); q = g.go(l, [[s] for s in S], 2000); print('S', S, 'res', int(q['res'][0]), 'fr', int(q['fr'][0]), 'fin_f', int(q['fin_f'][0]), 'fuel', round(float(q['fuel'][0]), 3), 'bands', g.bands(l, S))
    X = wideX(l0); print('full', report(l, S, X)); print('nosun win', round(float((g.res(dict(l, sun=[]), X, maxf=2000) == 1).any(1).mean()), 3), 'ph2 win', round(float((g.res(full(l0, R, sun, 2.0), X, maxf=2000) == 1).any(1).mean()), 3), 'secs', round(time.time() - t0))
