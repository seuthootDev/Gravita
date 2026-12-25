# T158a (Stage 146): 출발 프레임(shift) 묶음용 sim42 사본 _sim42c146.py — 밀리초 펄서·혜성·캐링턴(지자기)·바람 띠에 SH[e]. PER 240
# (펄서 on/off 0.5·1초, 혜성 4초 간격, 캐링턴 flip 2·4초 = 모두 240 약수). run(l, L, A1, N1, G=0, N2=0). python t158a_fast.py <in.json> = sim42와 같은지.
import os, numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, '_sim42c146.py'); PER = 240
s = open(os.path.join(D, 'sim42.py'), encoding='utf-8').read()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
sub('nf = max(maxf, 1)', 'nf = max(maxf, 1) + 240')
sub('pulsar_flag and pon[j, f] and', 'pulsar_flag and pon[j, f + SH[e]] and')
sub('rx = x - CTP[j, f, 0]; ry = y - CTP[j, f, 1]; dx = CTP[j, f, 2]; dy = CTP[j, f, 3]', 'fc_ = f + SH[e]; rx = x - CTP[j, fc_, 0]; ry = y - CTP[j, fc_, 1]; dx = CTP[j, fc_, 2]; dy = CTP[j, fc_, 3]')
sub('astp[j, f, 0], astp[j, f, 1]', 'astp[j, f + SH[e], 0], astp[j, f + SH[e], 1]')
sub('if (WBon[j, f] == 1 or (WBon[j, f] == 2 and not infin))', 'if (WBon[j, f + SH[e]] == 1 or (WBon[j, f + SH[e]] == 2 and not infin))')
sub('if inG and (GEOon[j, f] == 1 or (GEOon[j, f] == 2 and not infin)):', 'if inG and (GEOon[j, f + SH[e]] == 1 or (GEOon[j, f + SH[e]] == 2 and not infin)):')
if not os.path.exists(P) or open(P, encoding='utf-8').read() != s: open(P, 'w', encoding='utf-8', newline='\n').write(s)
import _sim42c146 as M
def run(l, L, A1, N1, G=0, N2=0, maxf=900, **kw):
    L, A1, N1, G, N2 = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, int)) for x in (L, A1, N1, G, N2)])]; B = A1 + N1; A2 = B + G
    return M.run(l, A1, B, A2=A2, B2=A2 + N2, L=0, maxf=maxf, shift=L % PER, **kw)
if __name__ == '__main__':
    import sys, json, sim42, t158a_g as g; r = np.random.default_rng(0); bad = tot = 0; codes = {}
    o, l0, S = json.load(open(sys.argv[1]))[0]
    for mode in (1, 2, 3):
        l = g.full(l0, mode)
        for L in range(0, 240, 16):
            a, n = [np.maximum(0, v + r.integers(-40, 41, 120)) for v in S[mode-1][1:3]]
            x = run(l, L, a, n, 0, 0, 800); y = sim42.run(l, L+a, L+a+n, L=L, maxf=L + 800)
            bad += int((x['res'] != y['res']).sum() + (np.where(x['res'] > 0, x['fr'] + L, 0) != np.where(y['res'] > 0, y['fr'], 0)).sum()); tot += 120
            for v in y['res'].tolist(): codes[v] = codes.get(v, 0) + 1
    print('eq fails', bad, '/', tot, 'codes', codes)
