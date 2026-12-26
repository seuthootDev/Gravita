# T158d (Stage 149): 출발 프레임(shift) 묶음용 sim42 사본 _sim42d149.py — t158c_fast와 같은 대치(포대·TGF·원반 각·불안정 웜홀·바람 켜짐·코로나·폭풍 자리).
# 박자: 극저온탄·강화 설치탄·강화 TGF·불안정 웜홀·청색 거성 플레어 240 · 강착원반 360 → PER 720(148의 3600보다 5배 쌈).
# run(l, L, A1, N1, maxf) = 출발 L에 떠나 L+A1부터 N1프레임 밂(프레임은 출발 기준). python t158d_fast.py = sim42와 같은지 검사(합성 배치, 149 기믹 전부 + 방 포인트 태양풍·가속 반사판).
import os, numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, '_sim42d149.py'); PER = 720
s = open(os.path.join(D, 'sim42.py'), encoding='utf-8').read()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
sub('nf = max(maxf, 1)', 'nf = max(maxf, 1) + 720')
sub('g = f + sh_ - i_*FRB_REPEAT_GAP', 'g = f + SH[e] + sh_ - i_*FRB_REPEAT_GAP')
sub('gm = GM[j, f]', 'gm = GM[j, f + SH[e]]')
sub('pulsar_flag and pon[j, f] and', 'pulsar_flag and pon[j, f + SH[e]] and')
sub('rx = x - CTP[j, f, 0]; ry = y - CTP[j, f, 1]; dx = CTP[j, f, 2]; dy = CTP[j, f, 3]', 'fc_ = f + SH[e]; rx = x - CTP[j, fc_, 0]; ry = y - CTP[j, fc_, 1]; dx = CTP[j, fc_, 2]; dy = CTP[j, fc_, 3]')
sub('astp[j, f, 0], astp[j, f, 1]', 'astp[j, f + SH[e], 0], astp[j, f + SH[e], 1]')
sub('g = f + int(TUf[j, 5]); per = int(TUf[j, 6])', 'g = f + SH[e] + int(TUf[j, 5]); per = int(TUf[j, 6])')
sub('age = (f + int(TUf[j, 5])) % int(TUf[j, 6])', 'age = (f + SH[e] + int(TUf[j, 5])) % int(TUf[j, 6])')
sub('elif tp == J_TGF and (f + sh_) % k_jet_period < k_tgf_flash:', 'elif tp == J_TGF and (f + SH[e] + sh_) % k_jet_period < k_tgf_flash:')
sub('if (WBon[j, f] == 1 or (WBon[j, f] == 2 and not infin))', 'if (WBon[j, f + SH[e]] == 1 or (WBon[j, f + SH[e]] == 2 and not infin))')
sub('if inG and (GEOon[j, f] == 1 or (GEOon[j, f] == 2 and not infin)):', 'if inG and (GEOon[j, f + SH[e]] == 1 or (GEOon[j, f + SH[e]] == 2 and not infin)):')
sub('math.hypot(x-stp[jj, f, 0], y-stp[jj, f, 1]) < HUf[j, 1]', 'math.hypot(x-stp[jj, f + SH[e], 0], y-stp[jj, f + SH[e], 1]) < HUf[j, 1]')
sub('< crad[j, f]; ci += 1', '< crad[j, f + SH[e]]; ci += 1')
sub('_seg(x, y, cx, cy, stp[j, f, 0], stp[j, f, 1]) < ST_r[j]', '_seg(x, y, cx, cy, stp[j, f + SH[e], 0], stp[j, f + SH[e], 1]) < ST_r[j]')
sub('((f + WSEL + int(Wf[j, 14])) % int(Wf[j, 15]))', '((f + SH[e] + WSEL + int(Wf[j, 14])) % int(Wf[j, 15]))')
sub('- DKg[j, f]) % math.pi', '- DKg[j, f + SH[e]]) % math.pi')
if not os.path.exists(P) or open(P, encoding='utf-8').read() != s: open(P, 'w', encoding='utf-8', newline='\n').write(s)
import _sim42d149 as M
def run(l, L, A1, N1, maxf=900, **kw):
    L, A1, N1 = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, int)) for x in (L, A1, N1)])]
    return M.run(l, A1, A1 + N1, L=0, maxf=maxf, shift=L % PER, **kw)
def demo():  # 합성 배치: 149 기믹 전부(초대질량·불안정 웜홀·극저온탄·강화 설치탄·청색 거성·강화 TGF·행성 M) + 방 포인트(태양풍 띠·가속 반사판)
    return dict(ship=(120., 450.), v0=(210., 0.), wb=(0, 0, 1600, 900), fuel=.6, margin=140., vmax=420., G=(1450., 200.),
                planets=[dict(p=(900., 700.), cls=1), dict(p=(1200., 640.), cls=0, ab='tgf', strong=True, phase=.7)],
                sun=[dict(p=(1250., 330.), strong=True, period=4.0, on=1.2, phase=.5)],
                smbh=[dict(p=(620., 300.), phase=20.)],
                turret=[dict(p=(400., 820.), kind='freeze', aim=-80., reach=360., period=240, phase=.4, strong=True),
                        dict(p=(300., 120.), kind='deploy', aim=40., reach=260., period=240, phase=1.1, strong=True,
                             dep=dict(kind='wind', ang=-20., size=(220., 90.)))],
                wind=[dict(p=(1000., 520.), ang=-60., size=(240., 80.), strong=True)],
                refl=[dict(p=(1350., 600.), ang=1.2, len=120., boost=True)],
                worm=[dict(p=(800., 480.), partner=1, alt=2, ph=37, off=(40., 0.), off_b=(40., 0.)), dict(p=(1100., 200.), partner=-1, exit=True),
                      dict(p=(1100., 780.), partner=-1, exit=True)])
if __name__ == '__main__':
    import sim42; r = np.random.default_rng(0); bad = tot = 0; codes = {}
    VAR = [((620., 300.), (210., 0.)), ((700., 120.), (260., -40.)), ((560., 760.), (260., -40.)), ((900., 100.), (210., 0.))]
    for sm, v0 in VAR:
     l = demo(); l['smbh'][0]['p'] = sm; l['v0'] = v0
     for L in list(range(0, 720, 31)):
         a, n = [np.maximum(0, v + r.integers(-40, 41, 100)) for v in (40, 30)]
         x = run(l, L, a, n, 800); y = sim42.run(l, L+a, L+a+n, L=L, maxf=L + 800)
         bad += int((x['res'] != y['res']).sum() + (np.where(x['res'] > 0, x['fr'] + L, 0) != np.where(y['res'] > 0, y['fr'], 0)).sum()); tot += 100
         for v in y['res'].tolist(): codes[v] = codes.get(v, 0) + 1
    print('eq fails', bad, '/', tot, 'codes', codes)
