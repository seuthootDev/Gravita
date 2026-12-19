# T142e Stage 115 전체 확인: python t142e_x.py [st=4,3,2] [var...]  — 창·깊이·방치·강화판 끔 비교
import sys, os, copy, numpy as np, t142e_g as g, t142e_lay as t
st = tuple(int(x) for x in (sys.argv[1] if len(sys.argv) > 1 and __name__ == '__main__' else '4,3,2').split(','))
def V(l, what):
    q = copy.deepcopy(l)
    if what == 'giant_off': [s.update(item='ability_off') for s in q['sun']]
    elif what == 'sm_plain': q['smbh'][0]['item'] = 'ability_off'
    elif what == 'F_plain': q['smbh'][1]['item'] = 'ability_off'
    elif what == 'ref_off': [r_.update(item='ability_off') for r_ in q['refl']]
    elif what == 'tgf_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'tgf']
    elif what == 'comet_off': [c.update(item='ability_off') for c in q['comet']]
    elif what == 'no_comet': q['comet'] = []
    elif what == 'tgf_none': q['planets'] = [p for p in q['planets'] if p.get('ab') != 'tgf']
    return q
def summ(name, l):
    ax, o = g.lattice(l, st); W = o['res'] == 1; LS = ax[0]
    good = W & ~W[..., :1] & ~W[..., -1:]
    Lw = good.any(axis=(1, 2)); runs = []
    for i, L in enumerate(LS):
        if Lw[i] and (not runs or runs[-1][1] != LS[i - 1]): runs.append([int(L), int(L)])
        elif Lw[i]: runs[-1][1] = int(L)
    print(name, 'W', int(W.sum()), 'good', int(good.sum()), 'idle-lat', int(W[..., 0].sum()), 'Lw', round(float(Lw.mean()), 3), 'runs', runs,
          'depth', round(g.depth(good, st), 1), 'bo>0', round(float((good & (o['bo'] > 0)).sum()/max(good.sum(), 1)), 3),
          'used max', round(float(o['used'][good].max()) if good.any() else 0, 2), flush=True)
    return ax, o, good
if __name__ == '__main__':
    l = t.base()
    ax, o, good = summ('base', l)
    codes, cnt = np.unique(o['res'], return_counts=True); print('res codes', dict(zip(codes.tolist(), cnt.tolist())))
    for v in sys.argv[2:]: summ(v, V(l, v))
    if os.environ.get('IDLE'): print('idle any (step1):', g.idle_any(l, 1))
