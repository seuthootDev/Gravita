# T96v: Stage 35 피날레 마감 검사 — 맵 폭(2000 vs 2080)·궤적 x 최대·피날레 기믹 하나씩 빼기(RULES "끄면 달라지는 것만").
#  사용: T96N_W=2080 python t96v.py [drop|xmax]
import sys, copy, numpy as np, t96n as K, t96n_fin as F, t96n_chk as Ch
def drop_runs():
    base = F.L(); nP = len(K.old_lay()['planets']); nS = len(K.old_lay()['sun']); nW = len(K.old_lay()['worm'])
    def no_sprite(l): l['planets'] = l['planets'][:nP]
    def sprite_off(l): l['planets'][-1] = dict(l['planets'][-1], ab='none')
    def no_sun(l): l['sun'] = l['sun'][:nS]
    def no_worm2(l): l['worm'] = l['worm'][:nW+2]
    for nm, f in (('fin', None), ('요정 뺌', no_sprite), ('요정 능력 끔', sprite_off), ('태양 뺌', no_sun), ('모으는 웜홀 뺌', no_worm2)):
        l = copy.deepcopy(base)
        if f: f(l)
        g, sw, sn, c, *_ = Ch.goal_rate(l); print(nm, 'goal %.4f star %d/%d' % (g, sw, sn), c, flush=True)
def xmax():
    l = F.L(); R, r0, w, C = K.entries(); q = K.run(l, C, maxf=4000, trace=True)
    tr = np.array([np.stack(t) for t in q['tr']]); x = tr[:, 0, :]; nf = x.shape[0]
    fr = np.minimum(q['fr'], nf).astype(int); alive = np.arange(nf)[:, None] < fr[None, :]
    xm = np.where(alive, x, -1e9).max(axis=0); win = q['res'] == 1
    print('wb', l['wb'], 'x max (WIN) pct 50/90/99/100', np.percentile(xm[win], [50, 90, 99, 100]).round(1),
          'WIN over W:', int((xm[win] > l['wb'][2]).sum()), 'over W-12:', int((xm[win] > l['wb'][2] - 12).sum()), '/', int(win.sum()))
if __name__ == '__main__':
    m = sys.argv[1] if len(sys.argv) > 1 else 'drop'
    drop_runs() if m == 'drop' else xmax()
