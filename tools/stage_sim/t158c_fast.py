# T158c (Stage 148): 출발 프레임(shift) 묶음용 sim42 사본 _sim42c148.py — t156b_fast(포대·FRB·폭풍 자리 stp·혜성·지자기) + t156c_fast(강화 TGF 섬광·바람 선택·원반 각) 대치를 합침.
# 박자: 연사·확산 봉인탄·TGF 240 · 마그네타 SGR 300 × 거대 플레어 3 = 900 · 허리케인 공전(행성 M 둘레) 주기는 3600 약수로 고름 → PER 3600.
# 암흑 성운·아인슈타인 링은 보기만(결과에 영향 없음)이라 SH 없음.
# run(l, L, A1, N1, maxf) = 출발 L에 떠나 L+A1부터 N1프레임 밂(프레임은 출발 기준). python t158c_fast.py = sim42와 같은지 검사(합성 배치, 148 기믹 전부).
import os, numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, '_sim42c148.py'); PER = 3600
s = open(os.path.join(D, 'sim42.py'), encoding='utf-8').read()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
sub('nf = max(maxf, 1)', 'nf = max(maxf, 1) + 3600')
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
import _sim42c148 as M
def run(l, L, A1, N1, maxf=900, **kw):
    L, A1, N1 = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, int)) for x in (L, A1, N1)])]
    return M.run(l, A1, A1 + N1, L=0, maxf=maxf, shift=L % PER, **kw)
def demo():  # 합성 배치: 148 기믹 전부(연사·확산 봉인탄·거대 플레어 마그네타·강화 TGF·행성 M + 공전 허리케인·암흑 성운)
    import math
    return dict(ship=(120., 450.), v0=(210., 0.), wb=(0, 0, 1600, 900), fuel=.6, margin=140., vmax=420., G=(1450., 300.),
                planets=[dict(p=(520., 640.), cls=0, ab='magnetar', strong=True, spin=1, phase=1.3), dict(p=(900., 420.), cls=1),
                         dict(p=(1200., 640.), cls=0, ab='tgf', strong=True, phase=.7)],
                turret=[dict(p=(400., 160.), kind='laser', aim=80., reach=420., period=240, phase=.4, strong=True),
                        dict(p=(700., 120.), kind='shell', aim=100., reach=220., period=240, phase=1.2, strong=True)],
                storm=[dict(p=(900., 420.), r=40., strong=True, orbit=(900., 420., 230., 2*math.pi/4.0, 0.5))],
                clouds=[dict(p=(1100., 300.), r=60., strong=True, travel=(0., 80.), phase=0.)])
if __name__ == '__main__':
    import sim42; r = np.random.default_rng(0); bad = tot = 0; codes = {}; l = demo()
    for L in list(range(0, 3600, 157)):
        a, n = [np.maximum(0, v + r.integers(-40, 41, 100)) for v in (40, 30)]
        x = run(l, L, a, n, 800); y = sim42.run(l, L+a, L+a+n, L=L, maxf=L + 800)
        bad += int((x['res'] != y['res']).sum() + (np.where(x['res'] > 0, x['fr'] + L, 0) != np.where(y['res'] > 0, y['fr'], 0)).sum()); tot += 100
        for v in y['res'].tolist(): codes[v] = codes.get(v, 0) + 1
    print('eq fails', bad, '/', tot, 'codes', codes)
