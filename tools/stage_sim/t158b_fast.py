# T158b (Stage 147): 출발 프레임(shift) 묶음용 sim42 사본 _sim42c147.py — 캐링턴(지자기, 이미 SH)·반복 FRB·중력건(GM)·포대 탄·혜성에 SH[e]. PER 720
# (FRB 180f, 역중력건 240f, 혜성 4초 간격, 캐링턴 flip 2·4초 → 720 약수). run(l, L, A1, N1, maxf) = 출발 L에 떠나 L+A1부터 N1프레임 밂(프레임은 출발 기준).
# python t158b_fast.py eq <in.json> = sim42와 같은지(층 셋 다).
import os, numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, '_sim42c147.py'); PER = 720
s = open(os.path.join(D, 'sim42.py'), encoding='utf-8').read()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
sub('nf = max(maxf, 1)', 'nf = max(maxf, 1) + 720')
sub('pulsar_flag and pon[j, f] and', 'pulsar_flag and pon[j, f + SH[e]] and')
sub('rx = x - CTP[j, f, 0]; ry = y - CTP[j, f, 1]; dx = CTP[j, f, 2]; dy = CTP[j, f, 3]', 'fc_ = f + SH[e]; rx = x - CTP[j, fc_, 0]; ry = y - CTP[j, fc_, 1]; dx = CTP[j, fc_, 2]; dy = CTP[j, fc_, 3]')
sub('astp[j, f, 0], astp[j, f, 1]', 'astp[j, f + SH[e], 0], astp[j, f + SH[e], 1]')
sub('if (WBon[j, f] == 1 or (WBon[j, f] == 2 and not infin))', 'if (WBon[j, f + SH[e]] == 1 or (WBon[j, f + SH[e]] == 2 and not infin))')
sub('if inG and (GEOon[j, f] == 1 or (GEOon[j, f] == 2 and not infin)):', 'if inG and (GEOon[j, f + SH[e]] == 1 or (GEOon[j, f + SH[e]] == 2 and not infin)):')
sub('gm = GM[j, f]', 'gm = GM[j, f + SH[e]]')
sub('g = f + int(TUf[j, 5]); per = int(TUf[j, 6])', 'g = f + SH[e] + int(TUf[j, 5]); per = int(TUf[j, 6])')
sub('age = (f + int(TUf[j, 5])) % int(TUf[j, 6])', 'age = (f + SH[e] + int(TUf[j, 5])) % int(TUf[j, 6])')
sub('ally and ((f + int(TUf[j, 5]))', 'ally and ((f + SH[e] + int(TUf[j, 5]))')
sub('g = f + sh_ - i_*FRB_REPEAT_GAP', 'g = f + SH[e] + sh_ - i_*FRB_REPEAT_GAP')
if not os.path.exists(P) or open(P, encoding='utf-8').read() != s: open(P, 'w', encoding='utf-8', newline='\n').write(s)
import _sim42c147 as M
def run(l, L, A1, N1, maxf=900, **kw):
    L, A1, N1 = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, int)) for x in (L, A1, N1)])]
    return M.run(l, A1, A1 + N1, L=0, maxf=maxf, shift=L % PER, **kw)
if __name__ == '__main__':
    import sys, json, sim42
    r = np.random.default_rng(0); bad = tot = 0; codes = {}
    import t158b_g as g
    l0 = json.load(open(sys.argv[2]))[0][1]
    for lay in g.layers(l0):
        for L in range(0, 720, 37):
            a = r.integers(0, 120, 60); n = r.integers(0, 60, 60)
            x = run(lay, L, a, n, 900); y = sim42.run(lay, L + a, L + a + n, L=L, maxf=L + 900)
            bad += int((x['res'] != y['res']).sum() + (np.where(x['res'] > 0, x['fr'] + L, 0) != np.where(y['res'] > 0, y['fr'], 0)).sum()); tot += 60
            for v in y['res'].tolist(): codes[v] = codes.get(v, 0) + 1
    print('eq fails', bad, '/', tot, 'codes', codes)
