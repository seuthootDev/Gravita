# T156c (Stage 143): 출발 프레임(shift) 묶음용 sim42 사본 _sim42c3.py — t152h_fast 대치 + 강화 TGF 섬광·강착원반 각에도 SH[e].
# 박자: SGR·급유선 300, 거대 플레어 900, 봉인탄·역중력건·TGF 240, 원반 360, 불안정 웜홀 240 → PER 3600. run(l, L, A1, N1, G, N2). python t156c_fast.py = sim42와 같은지 검사.
import os, numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, '_sim42c3.py'); PER = 3600
s = open(os.path.join(D, 'sim42.py'), encoding='utf-8').read()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
sub('nf = max(maxf, 1)', 'nf = max(maxf, 1) + 3600')
sub('gm = GM[j, f]', 'gm = GM[j, f + SH[e]]')
sub('pulsar_flag and pon[j, f] and', 'pulsar_flag and pon[j, f + SH[e]] and')
sub('g = f + int(TUf[j, 5]); per = int(TUf[j, 6])', 'g = f + SH[e] + int(TUf[j, 5]); per = int(TUf[j, 6])')
sub('age = (f + int(TUf[j, 5])) % int(TUf[j, 6])', 'age = (f + SH[e] + int(TUf[j, 5])) % int(TUf[j, 6])')
sub('((f + WSEL + int(Wf[j, 14])) % int(Wf[j, 15]))', '((f + SH[e] + WSEL + int(Wf[j, 14])) % int(Wf[j, 15]))')
sub('elif tp == J_TGF and (f + sh_) % k_jet_period < k_tgf_flash:', 'elif tp == J_TGF and (f + SH[e] + sh_) % k_jet_period < k_tgf_flash:')
sub('xg = (math.atan2(y-py, x-px) - DKg[j, f]) % math.pi', 'xg = (math.atan2(y-py, x-px) - DKg[j, f + SH[e]]) % math.pi')
if not os.path.exists(P) or open(P, encoding='utf-8').read() != s: open(P, 'w', encoding='utf-8', newline='\n').write(s)
import _sim42c3 as M
def run(l, L, A1, N1, G, N2, maxf=900, **kw):
    L, A1, N1, G, N2 = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, int)) for x in (L, A1, N1, G, N2)])]; B = A1 + N1; A2 = B + G
    return M.run(l, A1, B, A2=A2, B2=A2 + N2, L=0, maxf=maxf, shift=L % PER, **kw)
if __name__ == '__main__':
    import sim42; r = np.random.default_rng(0); bad = tot = 0; codes = {}
    l = dict(ship=(100., 300.), v0=(200., 0.), wb=(0, 0, 1600, 756), fuel=.4, margin=160., vmax=400., G=(1400., 500.),
             planets=[dict(p=(330., 420.), cls=0, ab='magnetar', strong=True, spin=1, phase=1.3), dict(p=(560., 180.), cls=1), dict(p=(700., 520.), cls=0, ab='tgf', strong=True, phase=.7)],
             turret=[dict(p=(500., 600.), kind='tanker', aim=-90., reach=500, period=300, phase=1.),
                     dict(p=(250., 150.), kind='shell', aim=60., reach=180., period=240, phase=1.2, strong=True),
                     dict(p=(400., 80.), kind='gun', aim=10., reach=170., period=240, phase=.5, target=1, up=False, strong=True)],
             smbh=[dict(p=(950., 330.), phase=20.)],
             worm=[dict(p=(1000., 640.), partner=1, alt=2, ph=37, off=(40., 0.), off_b=(40., 0.)), dict(p=(1250., 520.), partner=-1, exit=True), dict(p=(1250., 150.), partner=-1, exit=True)])
    for L in list(range(0, 3600, 157)):
        a, n, gp, m = [np.maximum(0, v + r.integers(-30, 31, 100)) for v in (40, 12, 60, 10)]
        x = run(l, L, a, n, gp, m, 800); y = sim42.run(l, L+a, L+a+n, A2=L+a+n+gp, B2=L+a+n+gp+m, L=L, maxf=L + 800)
        bad += int((x['res'] != y['res']).sum() + (np.where(x['res'] > 0, x['fr'] + L, 0) != np.where(y['res'] > 0, y['fr'], 0)).sum() + (x['cap_n'] != y['cap_n']).sum()); tot += 100
        for v in y['res'].tolist(): codes[v] = codes.get(v, 0) + 1
    print('eq fails', bad, '/', tot, 'codes', codes)
