# TG 확정 자리 검사: 저장 해법을 두 조작씩 함께 ±8(1f씩) 흔든 모든 입력이 캡슐에 안 닿고 결과가 캡슐 없을 때와 같은지 + 구조 해법 WIN.
import sys, itertools, numpy as np, sim40, tg_lay as T, t128c_lay as Y88
CAP = {88: ((166.8, 196.2), 98.7, 130.0), 96: ((506.0, 240.2), 107.7, 80.0), 103: ((141.8, 246.7), 64.0, 80.0), 112: ((932.3, 281.2), -51.6, 70.0), 121: ((263.6, 597.2), -63.7, 80.0), 128: ((653.0, 311.5), -106.0, 57.0)}
RUN = {88: (240, [258, 304]), 96: (40, [254, 276]), 103: (176, [259, 283]), 112: (48, [130, 146, 206, 216]), 121: (170, [196, 220, 390, 420]), 128: (112, [216, 250, 264, 299])}
def go(l, C):
    out = {k: np.zeros(len(C), t) for k, t in (('res', int), ('fr', int), ('tow_f', int), ('got', bool))}; two = C.shape[1] > 3
    for L in np.unique(C[:, 0]):
        m = C[:, 0] == L; c = C[m]; A = L + c[:, 1]; B = A + c[:, 2]
        q = sim40.run(l, A, B, L=int(L), maxf=int(L) + 1200, **(dict(A2=B + c[:, 3], B2=B + c[:, 3] + c[:, 4]) if two else {}))
        for k in out: out[k][m] = q[k]
    return out
for s, (p, ang, ln) in CAP.items():
    if len(sys.argv) > 1 and str(s) not in sys.argv[1:]: continue
    cap = [dict(p=p, ang=ang, speed=12.0, len=ln)]; bad = tot = 0
    for nm, (L, t) in T.SOL[s].items():
        l = T.itemlay(s) if nm == 'item' else T.lay(s); c = [L, t[0]-L, t[1]-t[0]] + ([t[2]-t[1], t[3]-t[2]] if len(t) > 2 else []); D = np.arange(-8, 9); C = []
        for i, j in itertools.combinations(range(len(c)), 2):
            for a in D:
                for b in D: q = list(c); q[i] += a; q[j] += b; C.append(q)
        C = np.unique(np.array(C), axis=0); C = C[(C >= 0).all(1)]; a = go(l, C); b = go(dict(l, rescue=cap), C); tot += len(C)
        bad += int(((b['tow_f'] >= 0) | (a['res'] != b['res']) | (a['fr'] != b['fr']) | (a['got'] != b['got'])).sum())
    if s == 88:
        for L in range(72, 281): bad += int(sim40.run(dict(Y88.main1(), rescue=cap), [L], [L], L=L, maxf=L + 1500)['tow_f'][0] >= 0) if abs(L - Y88.TESS_L) <= 8 else 0
        print('  88 main1 idle: L that touch', [L for L in range(72, 281) if sim40.run(dict(Y88.main1(), rescue=cap), [L], [L], L=L, maxf=L + 1500)['tow_f'][0] >= 0][:1], '..')
    L, t = RUN[s]; q = sim40.run(dict(T.lay(s), rescue=cap), [t[0]], [t[1]], L=L, maxf=L + 1500, **(dict(A2=[t[2]], B2=[t[3]]) if len(t) > 2 else {}))
    print(s, 'inputs', tot, 'changed', bad, '| rescue res', q['res'][0], 'resc', q['resc'][0], 'tow', q['tow_f'][0], 'fr', q['fr'][0], 'star', q['got'][0], 'fuel', round(float(q['fuel'][0]), 3), flush=True)
