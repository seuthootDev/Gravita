# T152e (Stage 135): t152d_fast + 초대질량 강착원반 틈 각에도 SH (사본 _sim42e.py). PER 720(연사·극저온 240, 역중력건 360, FRB 180).
# run(l, L, A1, N1, G, N2). python t152d_fast.py <in.json> = sim42와 같은지 검사.
import os, numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, '_sim42e.py'); PER = 720
s = open(os.path.join(D, 'sim42.py'), encoding='utf-8').read()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
sub('nf = max(maxf, 1)', 'nf = max(maxf, 1) + 720')
sub('gm = GM[j, f]', 'gm = GM[j, f + SH[e]]')
sub('pulsar_flag and pon[j, f] and', 'pulsar_flag and pon[j, f + SH[e]] and')
sub('rx = x - CTP[j, f, 0]; ry = y - CTP[j, f, 1]; dx = CTP[j, f, 2]; dy = CTP[j, f, 3]', 'fc_ = f + SH[e]; rx = x - CTP[j, fc_, 0]; ry = y - CTP[j, fc_, 1]; dx = CTP[j, fc_, 2]; dy = CTP[j, fc_, 3]')
sub('astp[j, f, 0], astp[j, f, 1]', 'astp[j, f + SH[e], 0], astp[j, f + SH[e], 1]')
sub('g = f + int(TUf[j, 5]); per = int(TUf[j, 6])', 'g = f + SH[e] + int(TUf[j, 5]); per = int(TUf[j, 6])')
sub('age = (f + int(TUf[j, 5])) % int(TUf[j, 6])', 'age = (f + SH[e] + int(TUf[j, 5])) % int(TUf[j, 6])')
sub('elif tp == J_TGF and (f + sh_) % k_jet_period < k_tgf_flash:', 'elif tp == J_TGF and (f + SH[e] + sh_) % k_jet_period < k_tgf_flash:')
sub('sh_ = int(FRBf[j, 4])', 'sh_ = int(FRBf[j, 4]) + SH[e]')
sub('- DKg[j, f]) % math.pi', '- DKg[j, f + SH[e]]) % math.pi')
if not os.path.exists(P) or open(P, encoding='utf-8').read() != s: open(P, 'w', encoding='utf-8', newline='\n').write(s)
import _sim42e as M
def run(l, L, A1, N1, G, N2, maxf=900, **kw):
    L, A1, N1, G, N2 = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, int)) for x in (L, A1, N1, G, N2)])]; B = A1 + N1; A2 = B + G
    return M.run(l, A1, B, A2=A2, B2=A2 + N2, L=0, maxf=maxf, shift=L % PER, **kw)
def test(l, S, n=60, step=48, w=40):
    import sim42; r = np.random.default_rng(0); bad = tot = 0; codes = {}
    for L in range(0, PER, step):
        a, k, gp, m = [np.maximum(0, v + r.integers(-w, w + 1, n)) for v in S[1:]]
        x = run(l, L, a, k, gp, m, 800); y = sim42.run(l, L+a, L+a+k, A2=L+a+k+gp, B2=L+a+k+gp+m, L=L, maxf=L + 800)
        bad += int((x['res'] != y['res']).sum() + (np.where(x['res'] > 0, x['fr'] + L, 0) != np.where(y['res'] > 0, y['fr'], 0)).sum()); tot += n
        for v in y['res'].tolist(): codes[v] = codes.get(v, 0) + 1
    return f'eq fails {bad} / {tot} codes {codes}'
