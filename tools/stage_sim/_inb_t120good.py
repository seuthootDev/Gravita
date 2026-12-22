import sys; ARG = sys.argv.pop(1)
import copy, numpy as np, sim37, _inb_t120 as T, t142j_ev as E
lh = E.var('hu_off'); lc = E.var('car_off')
def run_l(l, L, a1, n1, gg, n2):
    A = L + a1; B = A + n1; A2 = B + gg; B2 = A2 + n2
    return int(sim37.run(l, [A], [B], A2=[A2], B2=[B2], L=L, maxf=L + 2700)['res'][0])
def good(v):
    L, a1, n1, gg, n2 = v
    return dict(hu=run_l(lh, *v), car=run_l(lc, *v), noN2=run_l(T.l, L, a1, n1, gg, 0), noN1=run_l(T.l, L, a1, 0, gg + n1, n2))
for v in eval(ARG): print(v, good(v), flush=True)
