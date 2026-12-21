# T147j: 출발 프레임(shift) 묶음용 sim40 사본 _sim40j.py — 자이언트(초거대)·TGF·불안정 웜홀 박자에도 SH[e](SGR·거대 플레어는 원래 됨). 박자 240 × 900 = 3600.
# run(l, L, A1, N1, G, N2). test(l, S) = sim40과 같은지 검사.
import os, numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, '_sim40j.py'); PER = 3600
s = open(os.path.join(D, 'sim40.py'), encoding='utf-8').read()
for a, b in (('tp == J_TGF and (f + sh_) % k_jet_period', 'tp == J_TGF and (f + SH[e] + sh_) % k_jet_period'),
             ('on_ = (f + int(JETf[j, 7])) % k_jet_period', 'on_ = (f + SH[e] + int(JETf[j, 7])) % k_jet_period'),
             ('(f + WSEL + int(Wf[j, 14]))', '(f + SH[e] + WSEL + int(Wf[j, 14]))')):
    assert s.count(a) == 1, a; s = s.replace(a, b)
if not os.path.exists(P) or open(P, encoding='utf-8').read() != s: open(P, 'w', encoding='utf-8', newline='\n').write(s)
import _sim40j as M
def run(l, L, A1, N1, G, N2, maxf=900, **kw):
    L, A1, N1, G, N2 = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, int)) for x in (L, A1, N1, G, N2)])]; B = A1 + N1; A2 = B + G
    return M.run(l, A1, B, A2=A2, B2=A2 + N2, L=0, maxf=maxf, shift=L % PER, **kw)
def test(l, S, w=40, step=300, maxf=900):
    import sim40; r = np.random.default_rng(0); bad = tot = 0; codes = {}
    for L in range(0, 3600, step):
        L += int(r.integers(0, 60)); a, n, g, m = [np.maximum(0, v + r.integers(-w, w + 1, 100)) for v in S[1:]]; x = run(l, L, a, n, g, m, maxf); y = sim40.run(l, L+a, L+a+n, A2=L+a+n+g, B2=L+a+n+g+m, L=L, maxf=L+maxf)
        bad += int((x['res'] != y['res']).sum() + (np.where(x['res'] > 0, x['fr'] + L, 0) != np.where(y['res'] > 0, y['fr'], 0)).sum()); tot += 100
        for v in y['res'].tolist(): codes[v] = codes.get(v, 0) + 1
    return f'eq fails {bad} / {tot} codes {codes}'
