# T156d (Stage 144): 출발 프레임(shift) 묶음용 sim42 사본 _sim42d.py — t156b_fast 대치 + 요정 부채꼴 각(DKg)에도 SH[e](틀린 ◆ 거대 요정). PER 480
# (강화 설치탄 480 · 캐링턴 강화 주기 240 · 밀리초 펄서 60). 아인슈타인 링은 보기만이라 시뮬에 없음.
# run(l, L, A1, N1, G, N2). python t156d_fast.py <in.json> = sim42와 같은지 검사.
import os, numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, '_sim42d.py'); PER = 480
s = open(os.path.join(D, 'sim42.py'), encoding='utf-8').read()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
sub('nf = max(maxf, 1)', 'nf = max(maxf, 1) + 480')
sub('- DKg[j, f]) % math.pi', '- DKg[j, f + SH[e]]) % math.pi')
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
if not os.path.exists(P) or open(P, encoding='utf-8').read() != s: open(P, 'w', encoding='utf-8', newline='\n').write(s)
import _sim42d as M
def run(l, L, A1, N1, G, N2, maxf=900, **kw):
    L, A1, N1, G, N2 = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, int)) for x in (L, A1, N1, G, N2)])]; B = A1 + N1; A2 = B + G
    return M.run(l, A1, B, A2=A2, B2=A2 + N2, L=0, maxf=maxf, shift=L % PER, **kw)
if __name__ == '__main__':
    import sys, json, sim42, t156d_g as g; r = np.random.default_rng(0); bad = tot = 0; codes = {}
    C = json.load(open(sys.argv[1])); C = C if isinstance(C[0], list) else [C]
    for o, l0, S in C[:3]:
        for mode in (2, 1, 0):
            l = g.full(l0, mode)
            for L in range(0, PER, 24):
                a, n, gp, m = [np.maximum(0, v + r.integers(-40, 41, 120)) for v in S[1:]]
                x = run(l, L, a, n, gp, m, 800); y = sim42.run(l, L+a, L+a+n, A2=L+a+n+gp, B2=L+a+n+gp+m, L=L, maxf=L + 800)
                bad += int((x['res'] != y['res']).sum() + (np.where(x['res'] > 0, x['fr'] + L, 0) != np.where(y['res'] > 0, y['fr'], 0)).sum()); tot += 120
                for v in y['res'].tolist(): codes[v] = codes.get(v, 0) + 1
    print('eq fails', bad, '/', tot, 'codes', codes)
