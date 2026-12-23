# T152j Stage 140 전체 배치(넷째 바퀴, (B) 밀기 하나 판): 퍼즐 t152j_c.json(웜홀 입구 = 퍼즐 G) + 피날레 t152j_fin_9.json[0](출구 E 기준).
# 웜홀 = 입구(퍼즐 G) → 출구 전용(짧은 은하수 길 첫 점) → 길 끝 = 피날레 (0,0), 방향 h0. 피날레 영역 = 길 첫 점(vmax = v). Goal = E + 피날레 G.
# python t152j_lay.py → 기본 해법·넓은 표본(퍼즐만 vs 전체)·피날레 든 것 중 Goal·행성 하나씩 빼기
import os, sys, json, copy, time, math, numpy as np
os.environ['ORD'] = 'B'; import t152j_g as g
WM = 2400; E0 = (1405., 426.); RL = 80.
def load(cf='t152j_c.json', rf='t152j_fin_c.json', j=0):
    c = json.load(open(cf)); return c['l'], c['S'], json.load(open(rf))[j]
def full(l, R, E=E0):
    l = copy.deepcopy(l); A = lambda p: (round(E[0] + p[0], 1), round(E[1] + p[1], 1)); h = math.radians(R['h0']); B = (round(E[0] - RL*math.cos(h), 1), round(E[1] - RL*math.sin(h), 1))
    U = tuple(l.pop('G')); l['worm'] = [dict(p=U, partner=1, off=(0., 0.)), dict(p=B, partner=-1, exit=True, off=(0., 0.))]
    l['rail'] = [dict(pts=[B, tuple(E)])]; l['fin'] = dict(p=B, r=40., vmax=R['v']); l['planets'] = l['planets'] + [dict(p=A(p), cls=2) for p in R['pl']]
    l['G'] = A(R['G']); l['wb'] = (0, 0, WM, 756); return l
def go(l, X, mf=1500): return g.F.run(l, *X, maxf=mf)
def W_(l, X, mf=1500):
    P = g.g.fl_(X); q = go(l, P, mf); return (q['res'] == 1).reshape(len(X[0]), -1), q
if __name__ == '__main__':
    l0, S, R = load(); l = full(l0, R); t0 = time.time()
    q = g.F.run(l, *[[s] for s in S], maxf=1500, trace=True); print('S', S, 'res', int(q['res'][0]), 'fr', int(q['fr'][0]), 'fin_f', int(q['fin_f'][0]), 'fuel', round(float(q['fuel'][0]), 3))
    X = g.X_(l0, 1000); wp = g.Wn(l0, X)[0]; w, q = W_(l, X); ff = (q['fin_f'] > 0).reshape(w.shape)
    print('puzzle win', round(float(wp.any(1).mean()), 3), 'full win', round(float(w.any(1).mean()), 3), 'n', int(wp.sum()), int(w.sum()), 'fin->G', round(float(w[ff].mean()), 3), 'full&~puz', int((w & ~wp).sum()), 'puz&~full', int((wp & ~w).sum()))
    print('idle', int((go(l, (np.arange(0, 480, 2), 0, 0, 600, 0))['res'] == 1).sum()), 'nopush', int(W_(l, g.g.z(X, 2))[0].sum()))
    n = len(l0['planets'])
    for i in range(3):
        l2 = copy.deepcopy(l); l2['planets'].pop(n + i); print('drop fin planet', i, int(W_(l2, X)[0].sum()))
    print('secs', round(time.time() - t0))
