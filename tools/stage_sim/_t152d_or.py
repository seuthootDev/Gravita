import sys, json, copy, numpy as np, t152d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]
def grid(l, mode, fuel, Ls=np.arange(0, g.PER, 2), A=np.arange(0, 151, 3), st=2):
    a, n = [x.ravel() for x in np.meshgrid(A, np.arange(2, int(round(fuel*60)) + 1, st), indexing='ij')]
    return g.go(l, g.fl_((Ls, a, n, a*0, a*0)), mode)['res'].reshape(len(Ls), -1)
w = grid(l, 2, l['fuel']) == 1
for nm, k in [('las', 0), ('gun', 1), ('cr1', 2), ('cr2', 3)]:
    l2 = copy.deepcopy(l); l2['turret'][k]['strong'] = False; w2 = grid(l2, 2, l['fuel']) == 1
    print('orig', nm, 'lost %.2f new %.2f win %.3f' % ((w & ~w2).sum()/w.sum(), (w2 & ~w).sum()/w.sum(), w2.any(1).mean()))
for nm, k in [('cr1', 2), ('cr2', 3)]:
    for m, f in ((0, l['fuel']), (1, l['tf'])):
        print('off', nm, 'mode', m, 'goal', int((grid(g.off(l, ('turret', k)), m, f) == 1).sum()))
