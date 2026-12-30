# T147e Stage 125 전체 배치: 퍼즐 t147e_c.json(t147e_o_7[0]을 아이템 방치 WIN 0이 되게 흔든 것) + 웜홀 → 은하수 길 문 → 번개 사다리 t147e_fin2_21.json[3]. 평가 python t147e_lay.py
import json, copy, math, os, numpy as np, t147e_g as g
_o, _l, _S = json.load(open('t147e_c.json'))[0]; _F = json.load(open('t147e_fin2_21.json'))[3]
FUEL = 0.75; O = (float(os.environ.get('OX', 1640)), float(os.environ.get('OY', 225))); RL = 110; STORMS = [(1100, 50), (1440, 255)]  # 고정 폭풍 = 위쪽 샛길 · 출구로 바로 드는 샛길 막기
SOL = (254, 55, 21, 113, 26)
mv = lambda p: (round(p[0] + O[0], 1), round(p[1] + O[1], 1))
def base(fin=True):
    l = copy.deepcopy(_l); l['fuel'] = FUEL
    if not fin: return l
    E = mv(-g.u(_F['h0'])*RL); wi = l.pop('G'); l.pop('GR'); l['nP'] = len(l['planets'])
    l['worm'] = [dict(p=wi, partner=1, off=(0., 0.)), dict(p=E, partner=0, off=(0., 0.))]; l['fin'] = dict(p=E, r=40., vmax=_F['v'])
    l['rail'] = [dict(pts=[E, mv(-g.u(_F['h0'])*RL/2), mv((0, 0))])]
    l['planets'] += [dict(p=mv(j['p']), cls=0, ab='blue', strong=True, dir=j['dir']) for j in _F['js']]; l['refl'] += [dict(r, p=mv(r['p'])) for r in _F['rf']]; l['G'] = mv(_F['G'])
    l['storm'] += [dict(p=c, r=40.) for c in STORMS]; l['wb'] = (0, 0, 2140, 756); return l
def tank(X, f=FUEL): return X[:4] + (np.minimum(X[4], np.maximum(int(f*60) - X[2], 0)),)
def adds(l, storms, ex=True):
    l['storm'] += [dict(p=c, r=40.) for c in storms]
    if ex: l['worm'][1]['exit'] = True
    return l
if __name__ == '__main__':
    l = base(); p = base(False); X = tank(g.samples(SOL, 72000, seed=5)); w0 = g.res(p, X) == 1; R = g.res(l, X, maxf=1700); w = R == 1
    print('puzzle wins', int(w0.sum()), 'full wins', int(w.sum()), 'both', round(float((w & w0).sum()/w0.sum()), 3), 'full only', int((w & ~w0).sum()), 'fail codes', dict(zip(*[x.tolist() for x in np.unique(R[w0 & ~w], return_counts=True)])), 'Lw', w0.any(1).mean().round(3), w.any(1).mean().round(3))
    P = np.array([q['p'] for q in l['planets'][4:]]); T = []; i, j = np.where(w0)
    for q in np.random.default_rng(1).permutation(len(i))[:60]: T.append(g.xy(p, [int(X[0][i[q]])] + [int(x[j[q]]) for x in X[1:]])[1][:, :2])
    T = np.concatenate(T); print('puzzle path to finale planets min', [round(float(np.hypot(*(T - q).T).min())) for q in P], 'to exit', round(float(np.hypot(*(T - l['fin']['p']).T).min())))
    print('exit', l['fin'], 'planets', P.tolist(), 'refl', [(r['p'], r['ang'], r['len']) for r in l['refl']], 'G', l['G'])
    q = g.F.run(l, *[[s] for s in SOL], maxf=1700, trace=True); print('SOL', q['res'], q['fr'], 'used', q['used'], 'bounces', q['bounces'])
