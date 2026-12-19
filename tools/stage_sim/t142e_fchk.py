# T142e 피날레 수용 검사(PROMPT/ARCH T96g): 격자에서 진입 원에 든 칸의 추진을 진입 frame에서 잘라 입력 없이 Goal 비율 + 창·방치
# python t142e_fchk.py [st=4,3,2] [var]
import sys, os, copy, numpy as np, sim36, t142e_g as g, t142e_lay2 as t
st = tuple(int(x) for x in (sys.argv[1] if len(sys.argv) > 1 and __name__ == '__main__' else '4,3,2').split(','))
def V(l, v):
    q = copy.deepcopy(l)
    if v == 'ref2_off': q['refl'][1]['item'] = 'ability_off'
    elif v == 'giant_off': [s.update(item='ability_off') for s in q['sun']]
    elif v == 'sm_plain': q['smbh'][0]['item'] = 'ability_off'
    elif v == 'ref_off': q['refl'][0]['item'] = 'ability_off'
    elif v == 'tgf_off': [p.update(item='ability_off') for p in q['planets'] if p.get('ab') == 'tgf']
    elif v == 'comet_off': [c.update(item='ability_off') for c in q['comet']]
    return q
if __name__ == '__main__':
    l = t.base() if len(sys.argv) < 3 else V(t.base(), sys.argv[2])
    LS = np.arange(0, 720, st[0]); AS = np.arange(0, int(os.environ.get('AMAX', 150)), st[1]); NS = np.arange(0, g.nmax(l) + 1, st[2])
    a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel()
    tot = gl = win = 0; codes = {}; Lw = np.zeros(len(LS), bool); ex = []; idle = 0; bo0 = 0
    for i, L in enumerate(LS):
        q = sim36.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + 2000)
        rs = np.asarray(q['res']); w = rs == 1; win += int(w.sum()); idle += int(w[n == 0].sum())
        good = w & (n > 0); Lw[i] = good.any(); bo0 += int((good & (np.asarray(q['bounces']) < 2)).sum())
        if good.any() and len(ex) < 400: j = np.where(good)[0]; ex += [(int(L), int(a[k]), int(n[k])) for k in j[::max(1, len(j)//3)]]
        ff = np.asarray(q['fin_f']); m = ff >= 0
        if not m.any(): continue
        A = (L + a)[m]; B = np.maximum(np.minimum((L + a + n)[m], ff[m] - 1), A)
        r2 = np.asarray(sim36.run(l, A, B, L=int(L), maxf=int(L) + 2000)['res'])
        tot += int(m.sum()); gl += int((r2 == 1).sum())
        for c in r2: codes[int(c)] = codes.get(int(c), 0) + 1
    print('entered', tot, 'noinput-goal', round(gl/max(tot, 1), 3), 'codes', codes, '| wins', win, 'idle-wins', idle, 'Lw', round(float(Lw.mean()), 3), 'wins with <2 bounces', bo0)
    print('ex', ex[:8])
