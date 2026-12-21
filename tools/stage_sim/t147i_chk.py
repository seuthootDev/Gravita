# T147i 마감 확인: 별 해법 L, 방치(아이템 하나씩), 본 맵 1 Goal, 틀린 요소, 방 이어 돌리기. python t147i_chk.py
import json, copy, numpy as np, sim40, t147i_g as g, t137h_join as J, t147i_wrong as Wr
c = json.load(open('t147i_c.json')); l = c['l']; Rm = json.load(open('t147i_room.json'))[5]; wr = json.load(open('t147i_wr.json')); ST = (1008., 348.)
print('base', g.go(l, [[x] for x in [450, 37, 25, 222, 16]])['fr']); ls = dict(l, star=ST); o = []
for L in range(15, 900, 15):
    b = g.bands(ls, [L, 11, 25, 325, 14], got=True); o.append((min(b), sum(b), L, b))
print('star', sorted(o, reverse=True)[:4]); q = g.go(ls, [[x] for x in [450, 37, 25, 222, 16]]); print('base got', q['got'], q['res'])
print('idle main2', g.idle(l, 2, 1), 'main1', g.idle(l, 1, 1)); bad = {}
for i, n in enumerate(('sj', 'gs', 'fl', 'mt')):
    for it in ('ability_off', 'gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert'):
        k = g.idle(g.off(l, i, it), 2, 5)
        if k: bad[n + ':' + it] = k
for k_, n in (('W', 'W'), ('cs', 'com')): k = g.idle(g.off(l, k_), 2, 5); bad.update({n: k} if k else {})
print('idle with one item', bad)
r = np.random.default_rng(2); I = lambda a, b, n: r.integers(a, b, n); m = 3000; T = 24; X = [np.arange(0, 3600, 25), I(0, 200, m), I(0, T+1, m), I(0, 300, m), I(0, T+1, m)]; n = 0; h = 0
for q in np.array_split(X[0], 8): v = g.go(l, g.fl_([q]+X[1:]), 1)['res']; n += int((v == 1).sum()); h += int((v == 17).sum())
a, k = [x.ravel() for x in np.meshgrid(np.arange(0, 151), np.arange(0, T+1))]
for q in np.array_split(np.arange(0, 3600, 6), 30): n += int((g.go(l, g.fl_((q, a, k, a*0, a*0)), 1)['res'] == 1).sum())
print('main1 goal', n, 'core', h)
R = Wr.X_(3000, 15, np.random.default_rng(9)); print('wrong', Wr.wins(0, wr['0'][0], R), Wr.wins(1, wr['1'][1], R))
cf = Rm['cfg']; gl = J.gl; f = g.full(l, 1); Mo = [dict(c=gl(cf['pc']), cls=x['cls'], R=x['R'], w=x['w'], ph=x['ph'] + x['w']*Rm['S']/60) for x in cf['moons']]
f['planets'] = f['planets'] + [dict(p=gl(cf['pc']), cls=cf['pcls'])]; f['moons'] = Mo; f['tess'] = dict(hole=[tuple(l['O'])], room=dict(p=J.RP, size=(1152, 648), entry=tuple(cf['entry']), vel=tuple(cf['vel'])), points=[gl(Rm['w1']), gl(Rm['w2']), gl(Rm['ans'])])
_, L, A, N, cr, rem, r0, _ = Rm['b']; Z = np.arange(0, 25); q = sim40.run(f, 0*Z+L+A, 0*Z+L+A+N, L=L, maxf=1500, A2=cr+12+0*Z, B2=cr+12+Z); print('tess', L, A, N, 'core', q['core_f'][:2], 'N -> res,pt,frame', [(int(k), int(x), int(p), int(fr)) for k, x, p, fr in zip(Z, q['res'], q['pt'], q['fr'])])
