# T132d 요약: python t132d_sum.py sum|wrong
import sys, time, numpy as np, sim33 as S, t132d_lay as Y, t126
C = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 3: 'MOON', 4: 'MAP_OUT', 5: 'BH', 9: 'STORM', 11: 'JET', 16: 'POINT', 17: 'CORE'}
def items(lay):
    s = [('none', None, {}), ('fuel_boost', None, dict(ship_items=('fuel_boost',))), ('shield', None, dict(ship_items=('shield',)))]
    for i, p in enumerate(lay.get('planets', [])):
        if p['p'][0] > 1152: continue
        its = ['gravity_up', 'gravity_down', 'gravity_off'] + (['ability_off'] if p.get('ab') else [])
        for it in its:
            def fn(l, i=i, it=it):
                ps = [dict(q) for q in l['planets']]; ps[i]['item'] = it; return dict(l, planets=ps)
            s.append(('p%d_%s' % (i, it), fn, {}))
    if lay.get('wind'): s.append(('wind_off', lambda l: dict(l, wind=[dict(w, item='ability_off') for w in l['wind']]), {}))
    return s
def summ():
    L = Y.TESS_L; m1 = Y.main1()
    c = int(S.run(Y.main1(room=False), [L], [L], L=L, maxf=900)['core_f'][0])
    o = S.run(m1, [L, c + Y.ROOM_A], [L, c + Y.ROOM_A + Y.ROOM_N], L=L, maxf=2400)
    print('tess L', L, 'core', c, 'push', [c + Y.ROOM_A, c + Y.ROOM_A + Y.ROOM_N], C[int(o['res'][1])], 'pt', int(o['pt'][1]), 'pt_f', int(o['pt_f'][1]), 'fuel_left %.2f' % o['fuel'][1])
    print('tess idle', C[int(o['res'][0])], int(o['fr'][0]))
    lay2 = dict(Y.main2(Y.ANSWER), star=Y.STAR)
    for nm, L2, (a, b) in [('base', Y.LAUNCH, Y.SOL), ('star', Y.STAR_LAUNCH, Y.STAR_SOL)]:
        o = S.run(lay2, [a, 0], [b, 0], L=L2, maxf=2400)
        print(nm, C[int(o['res'][0])], 'fr', int(o['fr'][0]), 'fuel_left %.3f' % o['fuel'][0], 'star', int(o['got'][0]), '| idle', C[int(o['res'][1])], int(o['fr'][1]))
    for k in range(3):
        if k == Y.ANSWER: continue
        l = dict(Y.main2(k), star=Y.STAR)
        for nm, L2, (a, b) in [('base', Y.LAUNCH, Y.SOL), ('star', Y.STAR_LAUNCH, Y.STAR_SOL), ('idle', Y.LAUNCH, (0, 0))]:
            o = S.run(l, [a], [b], L=L2, maxf=2400); print('WRONG%d' % k, nm, C[int(o['res'][0])], int(o['fr'][0]))
def wrong():
    Ls = tuple(range(0, 180, 9)); As = range(0, 420, 3); Ns = range(1, int(Y.FUEL*90) + 2)
    for k in range(3):
        lay2 = Y.main2(k); t0 = time.time()
        r = t126.wrong_grid(lay2, Ls, As, Ns, items(lay2), maxf=1500, mod=S)
        print('P%d' % k, 'answer' if k == Y.ANSWER else 'wrong', r, 'sum', sum(r.values()), '%.0fs' % (time.time() - t0), flush=True)
if __name__ == '__main__':
    dict(sum=summ, wrong=wrong)[sys.argv[1]]()
