# T152h (Stage 138): 출발 프레임(shift) 묶음용 sim42 사본 _sim42h.py — t152c_fast 바꿈 + 불안정 웜홀 출구 선택에도 SH[e].
# 박자: SGR·급유선 300, 거대 플레어 900, 불안정 웜홀 240 → PER 3600. run(l, L, A1, N1, G, N2). python t152h_fast.py = sim42와 같은지 검사.
import os, numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, '_sim42h.py'); PER = 3600
s = open(os.path.join(D, 'sim42.py'), encoding='utf-8').read()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
sub('nf = max(maxf, 1)', 'nf = max(maxf, 1) + 3600')
sub('gm = GM[j, f]', 'gm = GM[j, f + SH[e]]')
sub('pulsar_flag and pon[j, f] and', 'pulsar_flag and pon[j, f + SH[e]] and')
sub('g = f + int(TUf[j, 5]); per = int(TUf[j, 6])', 'g = f + SH[e] + int(TUf[j, 5]); per = int(TUf[j, 6])')
sub('age = (f + int(TUf[j, 5])) % int(TUf[j, 6])', 'age = (f + SH[e] + int(TUf[j, 5])) % int(TUf[j, 6])')
sub('((f + WSEL + int(Wf[j, 14])) % int(Wf[j, 15]))', '((f + SH[e] + WSEL + int(Wf[j, 14])) % int(Wf[j, 15]))')
if not os.path.exists(P) or open(P, encoding='utf-8').read() != s: open(P, 'w', encoding='utf-8', newline='\n').write(s)
import _sim42h as M
def run(l, L, A1, N1, G, N2, maxf=900, **kw):
    L, A1, N1, G, N2 = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, int)) for x in (L, A1, N1, G, N2)])]; B = A1 + N1; A2 = B + G
    return M.run(l, A1, B, A2=A2, B2=A2 + N2, L=0, maxf=maxf, shift=L % PER, **kw)
if __name__ == '__main__':
    import sim42; r = np.random.default_rng(0); bad = tot = 0; codes = {}
    l = dict(ship=(100., 300.), v0=(200., 0.), wb=(0, 0, 1600, 756), fuel=.4, margin=160., vmax=400., G=(1400., 500.),
             planets=[dict(p=(330., 420.), cls=0, ab='magnetar', phase=1.3), dict(p=(800., 330.), cls=0, ab='magnetar', strong=True, spin=1, phase=2.2), dict(p=(560., 180.), cls=1)],
             turret=[dict(p=(500., 600.), kind='tanker', aim=-90., reach=500, period=300, phase=1.)],
             worm=[dict(p=(1000., 300.), partner=1, alt=2, ph=37, off=(40., 0.), off_b=(40., 0.)), dict(p=(1200., 520.), partner=-1, exit=True), dict(p=(1200., 150.), partner=-1, exit=True)])
    for L in list(range(0, 3600, 157)):
        a, n, gp, m = [np.maximum(0, v + r.integers(-30, 31, 100)) for v in (40, 12, 60, 10)]
        x = run(l, L, a, n, gp, m, 800); y = sim42.run(l, L+a, L+a+n, A2=L+a+n+gp, B2=L+a+n+gp+m, L=L, maxf=L + 800)
        bad += int((x['res'] != y['res']).sum() + (np.where(x['res'] > 0, x['fr'] + L, 0) != np.where(y['res'] > 0, y['fr'], 0)).sum() + (x['cap_n'] != y['cap_n']).sum()); tot += 100
        for v in y['res'].tolist(): codes[v] = codes.get(v, 0) + 1
    print('eq fails', bad, '/', tot, 'codes', codes)
