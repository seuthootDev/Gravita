# T147j 마감 확인: 저장 해법 셋(원본 sim40으로) · 띠 · 별 비율 · 방치 · 창 · 끔 비교. python t147j_chk.py [fast]
import sys, json, copy, numpy as np, sim40, t147j_lay as LY, t147j_g as g
SOL = [246, 95, 14, 83, 10]; STAR = [480, 106, 13, 59, 12]; ITEM = [465, 98, 14, 124, 10]; SP = (820., 653.); ITEMS = {'StrongTgf': 'ability_off'}
def one(L, s): a, n, k, m = s[1:]; z = s[0] + a; return sim40.run({k_: v for k_, v in L.items() if k_ != 'nP'}, [z], [z+n], A2=[z+n+k], B2=[z+n+k+m], L=s[0], maxf=s[0]+1600)
if __name__ == '__main__':
    c = json.load(open('t147j_c.json')); l, S = c['l'], c['S']; L = dict(LY.base(), star=SP); off = lambda L, i, it='ability_off': (lambda q: (q['planets'][i].update(item=it), q)[1])(copy.deepcopy(L)); B = LY.fine_X(l, S, 120, 2400, 31)
    for nm, s, q in (('base', SOL, L), ('star', STAR, L), ('item', ITEM, off(L, 0)), ('item without', ITEM, L), ('idle', [0]*5, L)):
        o = one(q, s); f = lambda X: (lambda z: (z['res'] == 1) & (z['got'] if nm == 'star' else True))(LY.run(q, X, 1500)); print(nm, s, 'res', o['res'][0], 'frame', o['fr'][0], 'left', (o['fuel'][0]/l['fuel']).round(2), 'star', o['got'][0], 'warps', o['warped'][0], 'heat', o['peak_heat'][0].round(2), 'bands', g.bands(l, s, f) if nm in ('base', 'star', 'item') else '')
    print('idle all L', int((LY.run(L, (np.arange(3600), 0, 0, 0, 0), 1500)['res'] == 1).sum()))
    if len(sys.argv) > 1: sys.exit()
    print(g.F.test({k: v for k, v in L.items() if k != 'nP'}, SOL, maxf=900)); q = LY.full(L, B, 1500, 12); w = q['res'] == 1; gd = w & (q['warped'] == 3) & (q['fin_f'] > 0); A = w.any(1); n = w.sum()
    print('win', A.mean().round(3), 'cells', n, 'skip a gate', int((w & ~gd).sum()), 'dens', (n/A.sum()/2400).round(4), 'star/win', (q['got'][w].mean()).round(2), 'left', np.percentile(q['fuel'][w]/l['fuel'], [10, 50, 90]).round(2)); print(''.join('#' if a else '.' for a in A))
    q0 = np.concatenate([g.go(l, g.fl_([x]+B[1:]))['w'].reshape(len(x), -1) for x in np.array_split(B[0], 6)]); print('A entries', q0.sum(), '-> goal', (w & q0).sum(), 'B entries win', int((w & ~q0).sum()))
    B = B[:1] + [x[::2] for x in B[1:]]; R = lambda L, X: LY.full(L, X, 1500, 6)['res'] == 1; w = w[:, ::2]; n = w.sum(); A = w.any(1); T = int(l['fuel']*60)
    for nm, i in (('push1', 2), ('push2', 4)): v = R(L, g.z(B, i)); print('without', nm, v.sum(), 'of', n)
    v = R(L, [B[0], np.arange(0, 330, 2), np.full(165, T+40), np.zeros(165, int), np.zeros(165, int)]); print('one long hold', v.sum(), 'L', v.any(1).mean().round(3))
    def cmp(nm, L2): v = R(L2, B); print(nm, 'win %.3f lost %.2f new %.2f' % (v.any(1).mean(), (w & ~v).sum()/n, (v & ~w).sum()/n))
    for i, nm in enumerate(('tgf', 'super', 'sprite', 'magtail', 'flare', 'fin1', 'fin2', 'fin3')): cmp(nm + ' -> original', off(L, i)); L2 = copy.deepcopy(L); L2['planets'][i]['ab'] = None; cmp(nm + ' none', L2)
    for i in (2, 5): L2 = copy.deepcopy(L); L2['worm'][i]['item'] = 'ability_off'; cmp(f'unstable {i} fixed A', L2)
