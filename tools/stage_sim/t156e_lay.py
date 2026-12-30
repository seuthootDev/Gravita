# 2026-12-31: 퍼즐 = t156e_c.json(lead에서 포대 셋·혜성·연료만 바꿔 출발 창을 넓힘).
# T156e Stage 145 전체 배치(셋째 바퀴, INBOX 2026-12-26 00:00 ③ (C)): 퍼즐 t156e_lead.json[0](임시 Goal = 은하수 길 문) + 피날레 t156e_fin_7.json[0].
# 피날레 틀(초대질량 (0,0))을 rot만큼 돌려(t156e_fin 상자와 같은 회전) 오른쪽에 놓고, 은하수 길 = [퍼즐 G, (중간점), 피날레 B_, E_]. 피날레 영역 = B_(vmax = v).
# python t156e_lay.py → 기본 해법·넓은 표본(퍼즐만 vs 전체)·피날레 든 것 중 Goal·피날레 요소 하나씩 빼기·방치    env OX OY(피날레 옮김)
import os, sys, json, copy, math, time, numpy as np
import t156e_g as g, t156e_fin as FN
WM = int(os.environ.get('WM', 2660)); HM = 756; MID = json.loads(os.environ.get('MID', 'null'))
def load(cf='t156e_c.json', rf='t156e_fin_7.json', j=0):
    o, l, S = json.load(open(cf))[0]; return l, S, json.load(open(rf))[j]
def rot(R):
    c, s = math.cos(math.radians(R['rot'])), math.sin(math.radians(R['rot'])); return lambda p: (p[0]*c + p[1]*s, -p[0]*s + p[1]*c)
def place(R):  # 피날레 틀 → 맵 좌표 변환 함수
    Q = rot(R); b = dict(R); l = FN.lay(b, G=tuple(R['G'])); q = FN.M.run(l, [10**6], [10**6], maxf=R['n'] + 30, trace=True)
    X = np.array([[z[i][0] for i in range(2)] for z in q['tr']]); P = [tuple(x) for x in X] + [tuple(np.array(e['p']) + d) for e in R['refl'] + [R['mag']] for d in ((-60, -60), (60, 60))]
    A = np.array([Q(p) for p in P]); ox = float(os.environ.get('OX', 1710)) - A[:, 0].min(); oy = float(os.environ.get('OY', HM/2)) - (A[:, 1].min() + A[:, 1].max())/2
    return lambda p: (round(float(Q(p)[0] + ox), 1), round(float(Q(p)[1] + oy), 1))
def full(l, R):
    l = copy.deepcopy(l); T = place(R); dr = -math.radians(R['rot']); a = math.radians(-R['tilt']); u = (math.cos(a), math.sin(a)); E_ = (0., -R['r']); B_ = (E_[0] - FN.RL*u[0], E_[1] - FN.RL*u[1])
    U = tuple(l.pop('G')); M_ = (B_[0] - FN.RL*u[0], B_[1] - FN.RL*u[1]); pts = [U] + ([tuple(MID)] if MID else []) + [T(M_), T(B_), T(E_)]
    l['rail'] = [dict(pts=pts)]; l['fin'] = dict(p=T(B_), r=40., vmax=R['v']); l['smbh'] = [dict(p=T((0., 0.)), phase=0.)]
    l['refl'] = l['refl'] + [dict(e, p=T(e['p']), ang=round(e['ang'] + dr, 4)) for e in R['refl']]
    m = R['mag']; l['planets'] = l['planets'] + [dict(m, p=T(m['p']), tail=round((m['tail'] - R['rot']) % 360, 1))]
    l['G'] = T(R['G']); l['wb'] = (0, 0, WM, HM); return l
def go(l, X, mf=1500): return g.F.run(g.full(l), *X, maxf=mf)
def W_(l, X, mf=1500):
    P = g.fl_(X); q = go(l, P, mf); return (q['res'] == 1).reshape(len(X[0]), -1), q
def ab(S): L, a, n, gp, m = S; return [L], [L + a], [L + a + n], [L + a + n + gp], [L + a + n + gp + m]
if __name__ == '__main__':
    l0, S, R = load(); l = full(l0, R); t0 = time.time()
    print('rail', l['rail'][0]['pts'], 'smbh', l['smbh'][0]['p'], 'G', l['G'], 'refl', [e['p'] for e in l['refl']], 'mag', l['planets'][-1]['p'])
    q = go(l, [[s] for s in S]); print('S', S, 'res', int(q['res'][0]), 'fr', int(q['fr'][0]), 'fin_f', int(q['fin_f'][0]), 'fuel_left', round(float(1 - q['used'][0]), 3))
    if 'quick' in sys.argv: sys.exit()
    X = g.samples(l0, S); wp = g.W2(l0, X); w, q = W_(l, X); ff = (q['fin_f'] > 0).reshape(w.shape)
    print('puzzle win', round(float(wp.any(1).mean()), 3), 'full win', round(float(w.any(1).mean()), 3), 'n', int(wp.sum()), int(w.sum()), 'fin->G', round(float(w[ff].mean()), 3), 'full&~puz', int((w & ~wp).sum()), 'puz&~full', int((wp & ~w).sum()))
    print('idle(L 1f)', int((go(l, (np.arange(0, 720), 0, 0, 600, 0))['res'] == 1).sum()), 'nopush', int(W_(l, g.z(g.z(X, 2), 4))[0].sum()), 'no push1', int(W_(l, g.z(X, 2))[0].sum()), 'no push2', int(W_(l, g.z(X, 4))[0].sum()))
    n = len(l0['refl'])
    for i in range(2):
        l2 = copy.deepcopy(l); l2['refl'].pop(n + i); print('drop fin refl', i, int(W_(l2, X)[0].sum()))
    l2 = copy.deepcopy(l); l2['planets'].pop(); print('drop mag', int(W_(l2, X)[0].sum()))
    print('secs', round(time.time() - t0))
