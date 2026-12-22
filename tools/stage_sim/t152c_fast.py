# T152c (Stage 133): 출발 프레임(shift) 묶음용 sim42 사본 _sim42c.py — 중력건 배율(GM)·포대 나이·소행성·지자기에도 SH[e]. 박자는 모두 PER(360)의 약수여야 함.
# run(l, L, A1, N1, G, N2). python t152b_fast.py <in.json> = sim42와 같은지 검사.
import os, numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, '_sim42c.py'); PER = 240
s = open(os.path.join(D, 'sim42.py'), encoding='utf-8').read()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
sub('nf = max(maxf, 1)', 'nf = max(maxf, 1) + 240')
sub('gm = GM[j, f]', 'gm = GM[j, f + SH[e]]')
sub('pulsar_flag and pon[j, f] and', 'pulsar_flag and pon[j, f + SH[e]] and')
sub('rx = x - CTP[j, f, 0]; ry = y - CTP[j, f, 1]; dx = CTP[j, f, 2]; dy = CTP[j, f, 3]', 'fc_ = f + SH[e]; rx = x - CTP[j, fc_, 0]; ry = y - CTP[j, fc_, 1]; dx = CTP[j, fc_, 2]; dy = CTP[j, fc_, 3]')
sub('astp[j, f, 0], astp[j, f, 1]', 'astp[j, f + SH[e], 0], astp[j, f + SH[e], 1]')
sub('g = f + int(TUf[j, 5]); per = int(TUf[j, 6])', 'g = f + SH[e] + int(TUf[j, 5]); per = int(TUf[j, 6])')
sub('age = (f + int(TUf[j, 5])) % int(TUf[j, 6])', 'age = (f + SH[e] + int(TUf[j, 5])) % int(TUf[j, 6])')
sub('elif tp == J_TGF and (f + sh_) % k_jet_period < k_tgf_flash:', 'elif tp == J_TGF and (f + SH[e] + sh_) % k_jet_period < k_tgf_flash:')
if not os.path.exists(P) or open(P, encoding='utf-8').read() != s: open(P, 'w', encoding='utf-8', newline='\n').write(s)
import _sim42c as M
def run(l, L, A1, N1, G, N2, maxf=900, **kw):
    L, A1, N1, G, N2 = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, int)) for x in (L, A1, N1, G, N2)])]; B = A1 + N1; A2 = B + G
    return M.run(l, A1, B, A2=A2, B2=A2 + N2, L=0, maxf=maxf, shift=L % PER, **kw)
if __name__ == '__main__':
    import sys, json, sim42, t152c_g as g; r = np.random.default_rng(0); bad = tot = 0; codes = {}
    for o, l0, S in json.load(open(sys.argv[1]))[:3]:
        l = g.full(l0)
        for L in range(0, PER, 24):
            a, n, gp, m = [np.maximum(0, v + r.integers(-40, 41, 120)) for v in S[1:]]
            x = run(l, L, a, n, gp, m, 800); y = sim42.run(l, L+a, L+a+n, A2=L+a+n+gp, B2=L+a+n+gp+m, L=L, maxf=L + 800)
            bad += int((x['res'] != y['res']).sum() + (np.where(x['res'] > 0, x['fr'] + L, 0) != np.where(y['res'] > 0, y['fr'], 0)).sum()); tot += 120
            for v in y['res'].tolist(): codes[v] = codes.get(v, 0) + 1
    print('eq fails', bad, '/', tot, 'codes', codes)
