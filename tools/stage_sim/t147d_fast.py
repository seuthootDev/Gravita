# sim40을 출발 프레임(shift) 묶음 한 번 호출로: 제트·펄서 박자에도 SH[e]를 더한 사본 _sim40b.py를 만들어 import(중력·기둥·섬광·펄서만 있는 배치용, 펄서 주기는 240의 약수).
# res(l, A, N, step, maxf) = t147d_g.res와 비트까지 같음(python t147d_fast.py 가 검사).
import os, numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, '_sim40b.py')
s = open(os.path.join(D, 'sim40.py'), encoding='utf-8').read()
for a, b in (('pulsar_flag and pon[j, f] and', 'pulsar_flag and pon[j, (f + SH[e]) % 240] and'), ('tp == J_TGF and (f + sh_) % k_jet_period', 'tp == J_TGF and (f + SH[e] + sh_) % k_jet_period'),
             ('on_ = (f + int(JETf[j, 7])) % k_jet_period', 'on_ = (f + SH[e] + int(JETf[j, 7])) % k_jet_period')):
    assert s.count(a) == 1, a; s = s.replace(a, b)
if not os.path.exists(P) or open(P, encoding='utf-8').read() != s: open(P, 'w', encoding='utf-8', newline='\n').write(s)
import _sim40b
def run(l, A, N, Ls, maxf=900, **kw):
    Ls = np.asarray(Ls); LL = np.repeat(Ls, len(A)); AA = np.tile(A, len(Ls)); NN = np.tile(N, len(Ls))
    return _sim40b.run(l, AA, AA + NN, L=0, maxf=max(maxf, 240), shift=LL, **kw)
def res(l, A, N, step=10, maxf=900, key='res'):
    Ls = np.arange(0, 240, step); return run(l, A, N, Ls, maxf)[key].reshape(len(Ls), len(A))
if __name__ == '__main__':
    import json, t147d_g as g; bad = tot = 0
    for x in open('_t147d_c.txt').read().splitlines()[::3]:
        c = json.loads(x)['c']
        for m, A, N in ((1, g.A1, g.N1), (2, g.A2, g.N2)):
            for kw in ({}, dict(tg='ability_off')):
                l = g.lay(c, m, **kw); a = g.res(l, A, N, 30); b = res(l, A, N, 30); bad += int((a != b).sum()); tot += a.size
    print('eq fails', bad, '/', tot)
