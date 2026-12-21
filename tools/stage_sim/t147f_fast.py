# T147f: 출발 프레임(shift) 묶음용 sim40 사본 _sim40f.py — 레이저·혜성·소행성·펄서·자이언트 박자에도 SH[e]. 박자는 모두 PER(240)의 약수여야 함.
# run(l, L, A1, N1, G, N2): 원소마다 출발 프레임이 다름. python t147f_fast.py <layout.json> = sim40과 같은지 검사.
import os, numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, '_sim40f.py'); PER = 240
s = open(os.path.join(D, 'sim40.py'), encoding='utf-8').read()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
sub('nf = max(maxf, 1)', 'nf = max(maxf, 1) + 240')
sub('pulsar_flag and pon[j, f] and', 'pulsar_flag and pon[j, f + SH[e]] and')
sub('rx = x - CTP[j, f, 0]; ry = y - CTP[j, f, 1]; dx = CTP[j, f, 2]; dy = CTP[j, f, 3]', 'fc_ = f + SH[e]; rx = x - CTP[j, fc_, 0]; ry = y - CTP[j, fc_, 1]; dx = CTP[j, fc_, 2]; dy = CTP[j, fc_, 3]')
sub('astp[j, f, 0], astp[j, f, 1]', 'astp[j, f + SH[e], 0], astp[j, f + SH[e], 1]')
sub('age = (f + int(TUf[j, 5])) % int(TUf[j, 6])', 'age = (f + SH[e] + int(TUf[j, 5])) % int(TUf[j, 6])')
if not os.path.exists(P) or open(P, encoding='utf-8').read() != s: open(P, 'w', encoding='utf-8', newline='\n').write(s)
import _sim40f as M
def run(l, L, A1, N1, G, N2, maxf=900, **kw):
    L, A1, N1, G, N2 = np.broadcast_arrays(*[np.asarray(x, int) for x in (L, A1, N1, G, N2)]); B = A1 + N1; A2 = B + G
    return M.run(l, A1.ravel(), B.ravel(), A2=A2.ravel(), B2=(A2 + N2).ravel(), L=0, maxf=maxf, shift=L.ravel() % PER, **kw)
if __name__ == '__main__':
    import sys, json, sim40, t147f_g as g; r = np.random.default_rng(0); bad = tot = las = 0
    for o, l0, S in json.load(open(sys.argv[1]))[:3]:
        for l in (g.full(l0), dict(l0)):   # 혜성이 레이저를 가리지 않게 혜성 없는 배치도
            for L in range(0, 240, 20):
                a, n, gp, m = r.integers(0, 120, 100), r.integers(0, 40, 100), r.integers(0, 150, 100), r.integers(0, 30, 100)
                x = run(l, L, a, n, gp, m, 700); y = sim40.run(l, L + a, L + a + n, A2=L + a + n + gp, B2=L + a + n + gp + m, L=L, maxf=L + 700)
                bad += int((x['res'] != y['res']).sum() + (np.where(x['res'] > 0, x['fr'] + L, 0) != np.where(y['res'] > 0, y['fr'], 0)).sum()); tot += 100; las += int((y['res'] == 15).sum())
    print('eq fails', bad, '/', tot, 'laser hits', las)
