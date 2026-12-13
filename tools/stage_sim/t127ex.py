# T127e Stage 85 확인 도구(sim32). python t127ex.py ev [k] | L
import sys, numpy as np
import sim32, t127e_lay as Y

PER = 120


def run2L(lay, P, L, maxf=1100, **kw):
    n = len(P); A = np.full(n, L); B = L + P[:, 0]
    o1 = sim32.run(lay, A, B, L=L, maxf=L+300, **kw); cf = o1['charge_f']
    a2 = np.where(cf >= 0, cf + 1 + P[:, 1], 10**6)
    return sim32.run(lay, A, B, A2=a2, B2=a2 + P[:, 2], L=L, maxf=L+maxf, **kw), cf


def grid(F, s1=1, sd=5, s2=1, dmax=90):
    return np.array([(n1, d2, n2) for n1 in range(0, F+1, s1) for d2 in range(0, dmax+1, sd) for n2 in range(1, F+1, s2)])


def ev(k=1, Ls=range(0, PER, 10), **kw):
    lay = Y.main2(k); F = int(round(lay['fuel']*60)); P = grid(F, 2, 10, 1)
    tot = 0; lw = []
    for L in Ls:
        o, cf = run2L(lay, P, L, **kw); w = o['res'] == 1; tot += w.sum(); lw.append(w.sum())
        if L == 0: print('  L0 res', np.bincount(o['res'], minlength=18).tolist())
    print('k', k, kw, 'win', tot, 'per L', lw)
    return tot


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'ev':
        ev(int(a[1]) if len(a) > 1 else 1)


def m1(Ls=range(0, PER, 2)):
    """본 맵 1: 방치 출발 L마다 코어 frame. 방: 코어 + a부터 N → 포인트."""
    lay0 = Y.main1(room=False); lay = Y.main1()
    cfs = {}
    for L in Ls:
        o = sim32.run(lay0, [L], [L], L=L, maxf=L+600); cfs[L] = int(o['core_f'][0]) if o['res'][0] == 17 else -1
    ok = [L for L in Ls if cfs[L] >= 0]
    print('core L', len(ok), '/', len(list(Ls)), 'core-L', min(cfs[L]-L for L in ok), max(cfs[L]-L for L in ok))
    print('  L', ''.join('#' if cfs[L] >= 0 else '.' for L in Ls))
    L = ok[0]; cf = cfs[L]
    for a in (0, 20, 40):
        Ns = np.arange(0, 91); A = np.full(len(Ns), cf + a); o = sim32.run(lay, np.r_[[L]*len(Ns)] * 0 + A, A + Ns, L=L, maxf=cf+900)
        pt = np.where(o['res'] == 16, o['pt'], -1 - o['res']); s = ''
        for n in Ns: s += {0: '●', 1: '▲', 2: '◆'}.get(int(pt[n]), '.')
        print('  L', L, 'a', a, s)
    return cfs


if __name__ == '__main__' and sys.argv[1] == 'm1':
    m1()


def summ(Ls=range(0, PER, 5)):
    import t127eps as S
    lay = dict(Y.main2(1), star=Y.STAR); F = 42; P = grid(F, 1, 10, 1)
    out = {}
    for name, l2, kw in S.items(lay) + [('ch_off', lay, dict(charger_on=False))]:
        s = 0; lw = []
        for L in Ls:
            o, _ = run2L(l2, P, L, **kw); ww = o['res'] == 1; s += int(ww.sum()); lw.append(int(ww.any()))
            if name == 'none' and L == 0:
                st = (ww & (o['got'] > 0)); print('  L0 win', ww.sum(), 'star', st.sum(), 'res', np.bincount(o['res'], minlength=18).tolist())
                tot = P[:, 0] + P[:, 2]; print('  L0 total N1+N2 win range', tot[ww].min(), tot[ww].max(), 'N2=F win', (ww & (P[:, 2] >= F)).sum())
                for n1 in range(0, F+1, 6):
                    r = [('%d:%s' % (d, ('%d-%d' % (P[ww & (P[:, 0] == n1) & (P[:, 1] == d), 2].min(), P[ww & (P[:, 0] == n1) & (P[:, 1] == d), 2].max())) if (ww & (P[:, 0] == n1) & (P[:, 1] == d)).any() else '-')) for d in range(0, 91, 30)]
                    print('   N1', n1, ' '.join(r))
        out[name] = (s, sum(lw))
    o = sim32.run(lay, [0], [0], maxf=1500); out['idle'] = int(o['res'][0])
    l2 = dict(lay, planets=[dict(lay['planets'][0], item='gravity_down')]); out['idle_pm_down'] = int(sim32.run(l2, [0], [0], maxf=1500)['res'][0])
    print(out)


if __name__ == '__main__' and sys.argv[1] == 'sum':
    summ()
