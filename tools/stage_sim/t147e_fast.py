# T147e: t147d_fast + 반복 FRB 박자에도 SH[e](출발 프레임)를 더한 sim40 사본 _sim40e.py. 제트·TGF·캐링턴·FRB·고정 폭풍·반사판·웜홀만 있는 배치용.
# run(l, L, A1, N1, G, N2) 원소마다 출발 프레임이 다름. python t147e_fast.py = sim40과 같은지 검사.
import os, numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, '_sim40e.py')
s = open(os.path.join(D, 'sim40.py'), encoding='utf-8').read()
for a, b in (('tp == J_TGF and (f + sh_) % k_jet_period', 'tp == J_TGF and (f + SH[e] + sh_) % k_jet_period'),
             ('on_ = (f + int(JETf[j, 7])) % k_jet_period', 'on_ = (f + SH[e] + int(JETf[j, 7])) % k_jet_period'),
             ('vx = v0[0]; vy = v0[1]', 'vx = v0[0] if v0.shape[0] == 2 else v0[2*e]; vy = v0[1] if v0.shape[0] == 2 else v0[2*e+1]'),  # v0가 2n칸이면 원소마다 다른 출발 속도
             ('g = f + sh_ - i_*FRB_REPEAT_GAP', 'g = f + SH[e] + sh_ - i_*FRB_REPEAT_GAP')):
    assert s.count(a) == 1, a; s = s.replace(a, b)
if not os.path.exists(P) or open(P, encoding='utf-8').read() != s: open(P, 'w', encoding='utf-8', newline='\n').write(s)
import _sim40e
def run(l, L, A1, N1, G, N2, maxf=1100, **kw):
    L, A1, N1, G, N2 = np.broadcast_arrays(*[np.asarray(x, int) for x in (L, A1, N1, G, N2)]); B = A1 + N1; A2 = B + G
    return _sim40e.run(l, A1, B, A2=A2, B2=A2 + N2, L=0, maxf=maxf, shift=L.ravel(), **kw)
if __name__ == '__main__':
    import sys, json, sim40; l = json.load(open(sys.argv[1]))[0][1]; r = np.random.default_rng(0); bad = tot = 0
    for L in range(0, 720, 24):
        a, n, g, m = r.integers(0, 120, 300), r.integers(0, 40, 300), r.integers(0, 150, 300), r.integers(0, 30, 300)
        x = run(l, L, a, n, g, m, 900); y = sim40.run(l, L + a, L + a + n, A2=L + a + n + g, B2=L + a + n + g + m, L=L, maxf=L + 900)
        bad += int((x['res'] != y['res']).sum() + (np.where(x['res'] > 0, x['fr'] + L, 0) != np.where(y['res'] > 0, y['fr'], 0)).sum()); tot += 300
    print('eq fails', bad, '/', tot)
