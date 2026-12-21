# T147h: 출발 프레임(shift) 묶음용 sim40 사본 _sim40h.py — 급유선(탄)·거성 코로나 박자에도 SH[e]. 박자는 모두 PER(300)의 약수.
# run(l, L, A1, N1, G, N2). python t147h_fast.py = 무작위 배치로 sim40과 같은지 검사.
import os, numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, '_sim40h.py'); PER = 300
s = open(os.path.join(D, 'sim40.py'), encoding='utf-8').read()
def sub(a, b):
    global s; assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
sub('nf = max(maxf, 1)', 'nf = max(maxf, 1) + 300')
sub('g = f + int(TUf[j, 5]); per = int(TUf[j, 6])', 'g = f + SH[e] + int(TUf[j, 5]); per = int(TUf[j, 6])')
sub('SUf[j, 0], SUf[j, 1]) < crad[j, f]', 'SUf[j, 0], SUf[j, 1]) < crad[j, f + SH[e]]')
if not os.path.exists(P) or open(P, encoding='utf-8').read() != s: open(P, 'w', encoding='utf-8', newline='\n').write(s)
import _sim40h as M
def run(l, L, A1, N1, G, N2, maxf=900, **kw):
    L, A1, N1, G, N2 = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, int)) for x in (L, A1, N1, G, N2)])]; B = A1 + N1; A2 = B + G
    return M.run(l, A1, B, A2=A2, B2=A2 + N2, L=0, maxf=maxf, shift=L % PER, **kw)
def test(l, S, w=40):
    import sim40; r = np.random.default_rng(0); bad = tot = cap = 0; codes = {}
    for L in range(0, 300, 20):
        a, n, g, m = [np.maximum(0, v + r.integers(-w, w + 1, 200)) for v in S[1:]]; x = run(l, L, a, n, g, m); y = sim40.run(l, L+a, L+a+n, A2=L+a+n+g, B2=L+a+n+g+m, L=L, maxf=L+900)
        bad += int((x['res'] != y['res']).sum() + (np.where(x['res'] > 0, x['fr'] + L, 0) != np.where(y['res'] > 0, y['fr'], 0)).sum() + (x['cap_n'] != y['cap_n']).sum()); tot += 200; cap += int(y['cap_n'].sum())
        for v in y['res'].tolist(): codes[v] = codes.get(v, 0) + 1
    return f'eq fails {bad} / {tot} caps {cap} codes {codes}'
if __name__ == '__main__':
    l = dict(ship=(100., 300.), v0=(190., 0.), wb=(0, 0, 1680, 756), fuel=.4, margin=160., vmax=380., G=(1500., 300.), planets=[dict(p=(600., 420.), cls=1, ab='mag', strong=True, spin=1, tail=-60.)],
             sun=[dict(p=(1000., 560.), strong=True, period=5.0, on=1.2, phase=.5)], turret=[dict(p=(700., 200.), kind='tanker', aim=180., reach=300, period=300, phase=1.)]); print(test(l, [0, 40, 15, 60, 15]))
