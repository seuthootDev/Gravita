# T147i: 출발 프레임(shift) 묶음용 sim40 사본 _sim40i.py — 자이언트(초거대)·혜성 박자에도 SH[e](SGR·거대 플레어는 원래 됨). 박자 240(기둥·혜성) × 900(거대 링) = 3600.
# run(l, L, A1, N1, G, N2). test(l, S) = sim40과 같은지 검사.
import os, numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, '_sim40i.py'); PER = 3600
s = open(os.path.join(D, 'sim40.py'), encoding='utf-8').read()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
sub('nf = max(maxf, 1)', 'nf = max(maxf, 1) + 240')
sub('on_ = (f + int(JETf[j, 7])) % k_jet_period', 'on_ = (f + SH[e] + int(JETf[j, 7])) % k_jet_period')
sub('rx = x - CTP[j, f, 0]; ry = y - CTP[j, f, 1]; dx = CTP[j, f, 2]; dy = CTP[j, f, 3]', 'fc_ = f + SH[e] % 240; rx = x - CTP[j, fc_, 0]; ry = y - CTP[j, fc_, 1]; dx = CTP[j, fc_, 2]; dy = CTP[j, fc_, 3]')
sub('astp[j, f, 0], astp[j, f, 1]', 'astp[j, f + SH[e] % 240, 0], astp[j, f + SH[e] % 240, 1]')
if not os.path.exists(P) or open(P, encoding='utf-8').read() != s: open(P, 'w', encoding='utf-8', newline='\n').write(s)
import _sim40i as M
def run(l, L, A1, N1, G, N2, maxf=900, **kw):
    L, A1, N1, G, N2 = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, int)) for x in (L, A1, N1, G, N2)])]; B = A1 + N1; A2 = B + G
    return M.run(l, A1, B, A2=A2, B2=A2 + N2, L=0, maxf=maxf, shift=L % PER, **kw)
def test(l, S, w=40, step=300):
    import sim40; r = np.random.default_rng(0); bad = tot = 0; codes = {}
    for L in range(0, 3600, step):
        L += int(r.integers(0, 60)); a, n, g, m = [np.maximum(0, v + r.integers(-w, w + 1, 100)) for v in S[1:]]; x = run(l, L, a, n, g, m); y = sim40.run(l, L+a, L+a+n, A2=L+a+n+g, B2=L+a+n+g+m, L=L, maxf=L+900)
        bad += int((x['res'] != y['res']).sum() + (np.where(x['res'] > 0, x['fr'] + L, 0) != np.where(y['res'] > 0, y['fr'], 0)).sum()); tot += 100
        for v in y['res'].tolist(): codes[v] = codes.get(v, 0) + 1
    return f'eq fails {bad} / {tot} codes {codes}'
