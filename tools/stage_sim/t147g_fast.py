# T147g: 출발 프레임(shift) 묶음용 sim40 사본 _sim40g.py — 봉인탄 박자에도 SH[e](SGR·거대 플레어는 원래 됨). 박자 PER 900(링 300 × 거대 셋째) — 포대 주기는 900의 약수.
# run(l, L, A1, N1, G1, N2, A3, N3): A3 = 출발 뒤 절대 프레임. python t147g_fast.py <json> = sim40과 같은지 검사.
import os, numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, '_sim40g.py'); PER = 900
s = open(os.path.join(D, 'sim40.py'), encoding='utf-8').read()
a = 'g = f + int(TUf[j, 5]); per = int(TUf[j, 6])'; assert s.count(a) == 1; s = s.replace(a, 'g = f + SH[e] + int(TUf[j, 5]); per = int(TUf[j, 6])')
if not os.path.exists(P) or open(P, encoding='utf-8').read() != s: open(P, 'w', encoding='utf-8', newline='\n').write(s)
import _sim40g as M
def run(l, L, A1, N1, G1, N2, A3, N3, maxf=1000, **kw):
    L, A1, N1, G1, N2, A3, N3 = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, int)) for x in (L, A1, N1, G1, N2, A3, N3)])]; B = A1 + N1; A2 = B + G1
    return M.run(l, A1, B, A2=A2, B2=A2 + N2, A3=A3, B3=A3 + N3, L=0, maxf=maxf, shift=L % PER, **kw)
if __name__ == '__main__':
    import sys, json, sim40, t147g_g as g; r = np.random.default_rng(0); bad = tot = seal = 0; codes = {}
    for o, l, S in json.load(open(sys.argv[1]))[:3]:
        S = list(S); S[5] = int(g.go(l, S)[1][0])
        for L in range(0, 900, 60):
            a, n, gp, m, c, k = [np.maximum(0, v + r.integers(-12, 13, 100)) for v in S[1:]]
            x = run(l, L, a, n, gp, m, c, k); y = sim40.run(l, L + a, L + a + n, A2=L + a + n + gp, B2=L + a + n + gp + m, A3=L + c, B3=L + c + k, L=L, maxf=L + 1000)
            bad += int((x['res'] != y['res']).sum() + (np.where(x['res'] > 0, x['fr'] + L, 0) != np.where(y['res'] > 0, y['fr'], 0)).sum()); tot += 100; seal += int(y['seal_n'].sum())
            for v in y['res'].tolist(): codes[v] = codes.get(v, 0) + 1
    print('eq fails', bad, '/', tot, 'seal hits', seal, 'codes', codes)
